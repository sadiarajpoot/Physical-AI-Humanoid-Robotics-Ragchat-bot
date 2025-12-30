"""
RAG Pipeline: Retrieve extracted data and test end-to-end functionality

This module implements the retrieval system that queries Qdrant for relevant chunks,
reconstructs contexts, and verifies accuracy of the book embeddings ingestion system.
"""
import os
import cohere
from qdrant_client import QdrantClient
from qdrant_client.http import models
from typing import List, Dict, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGRetriever:
    """
    Class to handle retrieval of book content from Qdrant using semantic search.
    """

    def __init__(self, qdrant_host: str = None, qdrant_api_key: str = None,
                 collection_name: str = "book_embeddings", cohere_api_key: str = None):
        """
        Initialize the RAG retriever with Qdrant and Cohere clients.

        Args:
            qdrant_host: Qdrant server host
            qdrant_api_key: Qdrant API key
            collection_name: Name of the Qdrant collection
            cohere_api_key: Cohere API key
        """
        # Load configuration from environment variables if not provided
        self.qdrant_host = qdrant_host or os.getenv("QDRANT_HOST")
        self.qdrant_api_key = qdrant_api_key or os.getenv("QDRANT_API_KEY")
        self.collection_name = collection_name
        self.cohere_api_key = cohere_api_key or os.getenv("COHERE_API_KEY")

        if not all([self.qdrant_host, self.qdrant_api_key, self.cohere_api_key]):
            raise ValueError("Missing required configuration. Please set QDRANT_HOST, QDRANT_API_KEY, and COHERE_API_KEY environment variables.")

        # Initialize clients
        self.qdrant_client = QdrantClient(
            url=self.qdrant_host,
            api_key=self.qdrant_api_key
        )

        self.cohere_client = cohere.Client(self.cohere_api_key)

        # Verify collection exists
        try:
            self.qdrant_client.get_collection(collection_name)
            logger.info(f"Connected to Qdrant collection: {collection_name}")
        except Exception as e:
            logger.error(f"Could not connect to collection {collection_name}: {e}")
            raise

    def query_embeddings(self, query_text: str, top_k: int = 5,
                        filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Query Qdrant for relevant text chunks based on semantic similarity.

        Args:
            query_text: The text query to search for
            top_k: Number of top results to return
            filters: Optional metadata filters to apply

        Returns:
            List of dictionaries containing the retrieved chunks with metadata
        """
        # Generate embedding for the query text
        response = self.cohere_client.embed(
            texts=[query_text],
            model="embed-english-v3.0",  # Using Cohere's English embedding model
            input_type="search_query"  # Specify this is a search query
        )

        query_embedding = response.embeddings[0]

        # Prepare filters for Qdrant
        qdrant_filters = None
        if filters:
            filter_conditions = []
            for key, value in filters.items():
                if isinstance(value, str):
                    # String equality filter - ensure index exists first
                    try:
                        # Create index for the field if it doesn't exist
                        self.qdrant_client.create_payload_index(
                            collection_name=self.collection_name,
                            field_name=key,
                            field_schema=models.KeywordIndexParams(
                                type="keyword"
                            )
                        )
                    except Exception:
                        # Index might already exist, continue
                        pass

                    filter_conditions.append(
                        models.FieldCondition(
                            key=key,
                            match=models.MatchValue(value=value)
                        )
                    )
                elif isinstance(value, list):
                    # Handle list of values for 'any' matching
                    try:
                        # Create index for the field if it doesn't exist
                        self.qdrant_client.create_payload_index(
                            collection_name=self.collection_name,
                            field_name=key,
                            field_schema=models.KeywordIndexParams(
                                type="keyword"
                            )
                        )
                    except Exception:
                        # Index might already exist, continue
                        pass

                    filter_conditions.append(
                        models.FieldCondition(
                            key=key,
                            match=models.MatchAny(any=value)
                        )
                    )

            if filter_conditions:
                qdrant_filters = models.Filter(must=filter_conditions)

        # Perform the search using query_points (newer Qdrant API)
        search_response = self.qdrant_client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            limit=top_k,
            query_filter=qdrant_filters,
            with_payload=True,
            with_vectors=False
        )

        # Format results - query_points returns a QueryResponse object with points
        results = []
        for result in search_response.points:
            chunk_data = {
                "content": result.payload.get("content", ""),
                "source_url": result.payload.get("source_url", ""),
                "chunk_id": result.payload.get("chunk_id", ""),
                "similarity_score": result.score,
                "metadata": {k: v for k, v in result.payload.items() if k not in ["content", "source_url", "chunk_id"]}
            }
            results.append(chunk_data)

        return results

    def reconstruct_context(self, chunk_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Reconstruct full contexts from specific chunk IDs.

        Args:
            chunk_ids: List of chunk IDs to retrieve

        Returns:
            List of dictionaries containing the full context for each chunk
        """
        # Create index for chunk_id field if it doesn't exist
        try:
            self.qdrant_client.create_payload_index(
                collection_name=self.collection_name,
                field_name="chunk_id",
                field_schema=models.KeywordIndexParams(
                    type="keyword"
                )
            )
        except Exception:
            # Index might already exist, continue
            pass

        # Create filter to search for specific chunk IDs
        filter_condition = models.Filter(
            must=[
                models.FieldCondition(
                    key="chunk_id",
                    match=models.MatchAny(any=chunk_ids)
                )
            ]
        )

        # Retrieve the specific chunks
        results = self.qdrant_client.scroll(
            collection_name=self.collection_name,
            scroll_filter=filter_condition,
            limit=len(chunk_ids)
        )

        # Format results
        reconstructed_contexts = []
        for point in results[0]:  # Results come as (points, next_page_offset)
            context_data = {
                "content": point.payload.get("content", ""),
                "source_url": point.payload.get("source_url", ""),
                "chunk_id": point.payload.get("chunk_id", ""),
                "full_metadata": point.payload
            }
            reconstructed_contexts.append(context_data)

        return reconstructed_contexts

    def search_by_metadata(self, metadata_filters: Dict[str, Any], top_k: int = 10) -> List[Dict[str, Any]]:
        """
        Search for chunks based on metadata filters only (without semantic similarity).

        Args:
            metadata_filters: Dictionary of metadata filters to apply
            top_k: Maximum number of results to return

        Returns:
            List of dictionaries containing the filtered chunks
        """
        # Create filter conditions with index creation
        filter_conditions = []
        for key, value in metadata_filters.items():
            # Create index for the field if it doesn't exist
            try:
                self.qdrant_client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name=key,
                    field_schema=models.KeywordIndexParams(
                        type="keyword"
                    )
                )
            except Exception:
                # Index might already exist, continue
                pass

            if isinstance(value, str):
                filter_conditions.append(
                    models.FieldCondition(
                        key=key,
                        match=models.MatchValue(value=value)
                    )
                )
            elif isinstance(value, list):
                filter_conditions.append(
                    models.FieldCondition(
                        key=key,
                        match=models.MatchAny(any=value)
                    )
                )

        if not filter_conditions:
            raise ValueError("At least one metadata filter must be provided")

        # Apply the filters
        search_filter = models.Filter(must=filter_conditions)

        # Retrieve points matching the filters
        results = self.qdrant_client.scroll(
            collection_name=self.collection_name,
            scroll_filter=search_filter,
            limit=top_k
        )

        # Format results
        formatted_results = []
        for point in results[0]:  # Results come as (points, next_page_offset)
            chunk_data = {
                "content": point.payload.get("content", ""),
                "source_url": point.payload.get("source_url", ""),
                "chunk_id": point.payload.get("chunk_id", ""),
                "metadata": {k: v for k, v in point.payload.items() if k not in ["content", "source_url", "chunk_id"]}
            }
            formatted_results.append(chunk_data)

        return formatted_results


def main():
    """
    Main function to demonstrate the RAG retrieval functionality.
    """
    print("Initializing RAG Retriever...")

    try:
        # Initialize the retriever
        retriever = RAGRetriever()

        print("\nRAG Retriever initialized successfully!")
        print("Testing functionality with sample queries...\n")

        # Test 1: Basic semantic search
        print("Test 1: Semantic search for 'humanoid robotics'")
        results = retriever.query_embeddings("humanoid robotics", top_k=3)
        for i, result in enumerate(results, 1):
            print(f"  {i}. Score: {result['similarity_score']:.3f}")
            print(f"     Content: {result['content'][:100]}...")
            print(f"     Source: {result['source_url']}")
            print()

        # Test 2: Search with metadata filter
        print("Test 2: Search with metadata filter for a specific URL")
        results = retriever.query_embeddings(
            "introduction to physical ai",
            top_k=3,
            filters={"source_url": "https://physical-ai-humanoid-robotics-textb-seven-lime.vercel.app/docs/intro"}
        )
        for i, result in enumerate(results, 1):
            print(f"  {i}. Score: {result['similarity_score']:.3f}")
            print(f"     Content: {result['content'][:100]}...")
            print()

        # Test 3: Context reconstruction
        if results:
            chunk_ids = [result['chunk_id'] for result in results]
            print("Test 3: Context reconstruction")
            contexts = retriever.reconstruct_context(chunk_ids[:2])  # Just first 2 for demo
            for i, context in enumerate(contexts, 1):
                print(f"  {i}. Full content from {context['source_url']}:")
                print(f"     {context['content'][:150]}...")
                print()

        # Test 4: Metadata-only search
        print("Test 4: Metadata-only search for chunks from a specific page")
        results = retriever.search_by_metadata(
            {"source_url": "https://physical-ai-humanoid-robotics-textb-seven-lime.vercel.app/docs/intro"},
            top_k=3
        )
        for i, result in enumerate(results, 1):
            print(f"  {i}. Content: {result['content'][:100]}...")
            print()

        print("All tests completed successfully!")

    except Exception as e:
        logger.error(f"Error during RAG retrieval: {e}")
        raise


if __name__ == "__main__":
    main()