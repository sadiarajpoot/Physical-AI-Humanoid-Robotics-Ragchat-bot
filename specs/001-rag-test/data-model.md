# Data Model: RAG Pipeline Retrieval & Validation

**Feature**: RAG Pipeline Retrieval & Validation
**Date**: 2025-12-26

## Entities

### Query Entity
- **Query Text** (string, required): Natural language search input from user
- **Top K** (integer, optional, default=5): Number of results to retrieve
- **Filters** (object, optional): Metadata constraints for search (e.g., source_url)
- **Metadata Filters** (object, optional): Additional metadata filtering parameters

### Result Entity
- **Content** (string, required): Retrieved text chunk content
- **Similarity Score** (float, required): Relevance measure (0.0-1.0)
- **Source URL** (string, required): Original source page URL
- **Chunk ID** (string, required): Unique identifier for the text chunk
- **Metadata** (object, optional): Additional metadata fields associated with the chunk

### SearchResult Collection
- **Query** (Query Entity, required): Original query that generated these results
- **Results** (array of Result Entity, required): Ranked list of retrieved chunks
- **Timestamp** (datetime, required): Time when query was executed
- **Execution Time** (float, required): Time taken to execute the query in seconds

### Configuration Entity
- **Qdrant Host** (string, required): Qdrant Cloud instance URL
- **Qdrant API Key** (string, required): Qdrant Cloud authentication key
- **Cohere API Key** (string, required): Cohere API authentication key
- **Collection Name** (string, required, default="book_embeddings"): Name of Qdrant collection
- **Embedding Model** (string, required, default="embed-english-v3.0"): Cohere embedding model to use
- **Embedding Input Type** (string, required, default="search_query"): Cohere input type for embeddings

## Relationships

### Query → Result
- One query generates multiple results (1-to-many relationship)
- Results are ranked by similarity score in descending order
- Each result is linked to its originating query

### Result → Source Page
- Each result has one source page (many-to-one relationship)
- Multiple results can originate from the same source page
- Source page is identified by the Source URL field

## Validation Rules

### Query Entity
- Query Text must be non-empty string with minimum length of 1 character
- Query Text must not exceed 1000 characters
- Top K must be between 1 and 100 (inclusive)
- Filters must be a valid key-value object with string values

### Result Entity
- Content must be non-empty string
- Similarity Score must be between 0.0 and 1.0 (inclusive)
- Source URL must be a valid URL format
- Chunk ID must be unique within the collection

### Configuration Entity
- Qdrant Host must be a valid URL
- Qdrant API Key must be a non-empty string
- Cohere API Key must be a non-empty string
- Collection Name must be a valid Qdrant collection name format

## State Transitions

### Query Processing States
1. **Received**: Query received and validated
2. **Encoding**: Query text being converted to embedding vector
3. **Searching**: Vector search being performed in Qdrant
4. **Post-processing**: Results being formatted and ranked
5. **Completed**: Results returned to user
6. **Failed**: Error occurred during processing

## Data Flow

### Query Processing Flow
1. User submits Query Entity with text and optional parameters
2. System validates Query Entity against validation rules
3. Query text is encoded to embedding vector using Cohere
4. Vector search is performed against Qdrant collection
5. Results are retrieved and ranked by similarity score
6. Result Entities are constructed with content, metadata, and scores
7. SearchResult Collection is assembled and returned to user