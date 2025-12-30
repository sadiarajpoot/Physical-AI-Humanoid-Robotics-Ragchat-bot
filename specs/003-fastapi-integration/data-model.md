# Data Model: FastAPI Backend Integration

## Query Request Entity

**Name**: QueryRequest
**Description**: Represents a query request from the frontend chatbot

**Fields**:
- `query` (string, required): The main user query text
- `selected_text` (string, optional): Optional selected text context to enhance the query
- `conversation_id` (string, optional): Identifier for maintaining conversation state
- `stream` (boolean, optional): Flag to indicate if streaming response is requested

**Validation Rules**:
- `query` must not be empty or whitespace only
- `query` length should be reasonable (e.g., max 10000 characters)
- `selected_text` if provided should be reasonably sized (e.g., max 5000 characters)

## Response Entity

**Name**: ChatResponse
**Description**: Represents the response from the RAG system

**Fields**:
- `response` (string, required): The grounded response to the user query
- `sources` (array of objects, required): List of source citations
- `conversation_id` (string, optional): Conversation identifier if state tracking enabled
- `error` (string, optional): Error message if processing failed

**Sources Object**:
- `url` (string, required): Source URL for the cited content
- `title` (string, optional): Title of the source document
- `relevance_score` (number, optional): Relevance score of the source

## Health Check Response Entity

**Name**: HealthResponse
**Description**: Response for the health check endpoint

**Fields**:
- `status` (string, required): Health status (e.g., "healthy", "degraded", "unhealthy")
- `timestamp` (string, required): ISO 8601 timestamp of the check
- `version` (string, optional): API version
- `dependencies` (object, optional): Status of dependencies like Qdrant