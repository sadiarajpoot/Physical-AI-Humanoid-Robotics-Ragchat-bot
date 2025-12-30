# Retrieval Tool Contract

## Tool: qdrant_retrieval

### Description
A function that retrieves relevant passages from the Physical AI & Humanoid Robotics textbook based on semantic similarity to a user query.

### Parameters
```json
{
  "query": {
    "type": "string",
    "description": "The natural language query to search for in the textbook",
    "required": true
  },
  "top_k": {
    "type": "integer",
    "description": "Number of top results to retrieve (default: 3)",
    "required": false,
    "default": 3,
    "minimum": 1,
    "maximum": 10
  }
}
```

### Response Format
```json
{
  "type": "object",
  "properties": {
    "passages": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "content": {
            "type": "string",
            "description": "The text content of the retrieved passage"
          },
          "source_url": {
            "type": "string",
            "description": "URL where this content originated in the textbook"
          },
          "similarity_score": {
            "type": "number",
            "description": "Similarity score between 0 and 1 indicating relevance"
          },
          "metadata": {
            "type": "object",
            "description": "Additional metadata like chapter, section, etc."
          }
        },
        "required": ["content", "source_url", "similarity_score"]
      }
    }
  },
  "required": ["passages"]
}
```

### Error Handling
- If no results are found, returns an empty passages array
- If query is empty or invalid, returns an error
- If Qdrant is unavailable, returns an error

### Usage Example
```json
{
  "query": "What is Physical AI?",
  "top_k": 3
}
```

Response:
```json
{
  "passages": [
    {
      "content": "Physical AI is a field that combines artificial intelligence with physical systems...",
      "source_url": "https://physical-ai-humanoid-robotics-textb-seven-lime.vercel.app/docs/overview/what-is-physical-ai",
      "similarity_score": 0.85,
      "metadata": {
        "chapter": "overview",
        "section": "what-is-physical-ai"
      }
    }
  ]
}
```