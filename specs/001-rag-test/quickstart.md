# Quickstart Guide: RAG Pipeline Retrieval & Validation

**Feature**: RAG Pipeline Retrieval & Validation
**Date**: 2025-12-26

## Prerequisites

### Environment Setup
1. Python 3.14+ installed
2. Access to Qdrant Cloud Free Tier with existing `book_embeddings` collection
3. Cohere API key for embedding generation
4. Network connectivity to Qdrant Cloud and Cohere API

### Required Environment Variables
```bash
export QDRANT_HOST="https://your-qdrant-instance.region.cloud.qdrant.io:6333"
export QDRANT_API_KEY="your-qdrant-api-key"
export COHERE_API_KEY="your-cohere-api-key"
```

### Dependencies Installation
```bash
pip install qdrant-client cohere python-dotenv requests
```

## Getting Started

### 1. Clone the Repository
```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the project root with your credentials:
```
QDRANT_HOST=https://your-qdrant-instance.region.cloud.qdrant.io:6333
QDRANT_API_KEY=your-qdrant-api-key
COHERE_API_KEY=your-cohere-api-key
```

### 4. Run the Retrieval Tool
```bash
python retrieve.py --query "What is Physical AI?"
```

## Basic Usage

### Simple Query
```bash
python retrieve.py --query "humanoid robotics fundamentals"
```

### Query with Result Limit
```bash
python retrieve.py --query "machine learning in robotics" --top-k 3
```

### Query with Metadata Filter
```bash
python retrieve.py --query "introduction to book" --filter-source-url "https://physical-ai-humanoid-robotics-textb-seven-lime.vercel.app/docs/intro"
```

### Validation Mode
```bash
python retrieve.py --validation-mode --test-queries-file test_queries.json
```

## Code Examples

### Basic Retrieval
```python
from retriever import RAGRetriever

# Initialize the retriever
retriever = RAGRetriever()

# Perform a basic search
results = retriever.query_embeddings("Physical AI concepts", top_k=5)

# Display results
for result in results:
    print(f"Score: {result['similarity_score']:.3f}")
    print(f"Content: {result['content'][:100]}...")
    print(f"Source: {result['source_url']}")
    print("---")
```

### Metadata Filtering
```python
# Search with metadata filters
results = retriever.query_embeddings(
    query_text="introduction content",
    top_k=3,
    filters={"source_url": "https://physical-ai-humanoid-robotics-textb-seven-lime.vercel.app/docs/intro"}
)
```

### Context Reconstruction
```python
# Get chunk IDs from search results
chunk_ids = [result['chunk_id'] for result in results[:3]]

# Reconstruct full context for these chunks
contexts = retriever.reconstruct_context(chunk_ids)

for context in contexts:
    print(f"Full content from {context['source_url']}:")
    print(context['content'])
```

## Validation Testing

### Run Sample Queries
The validation mode includes predefined test queries covering different book modules:

```bash
python retrieve.py --validation-mode
```

### Expected Results
- Query response time under 3 seconds
- Relevance rate above 80% for test queries
- Proper metadata filtering functionality
- Context reconstruction capability

## Troubleshooting

### Common Issues

#### Connection Errors
- Verify QDRANT_HOST, QDRANT_API_KEY, and COHERE_API_KEY environment variables
- Check network connectivity to cloud services
- Confirm Qdrant collection exists and is accessible

#### Empty Results
- Ensure the Qdrant collection contains embeddings from the book content
- Verify query text is not too short or too generic
- Check that the embedding model matches the one used for ingestion

#### Slow Performance
- Large top_k values may increase response time
- Complex metadata filters may impact performance
- Network latency to cloud services may vary