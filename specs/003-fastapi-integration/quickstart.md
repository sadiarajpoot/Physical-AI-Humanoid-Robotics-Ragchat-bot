# Quickstart Guide: FastAPI Backend Integration

## Setup

1. **Install Dependencies**:
   ```bash
   pip install fastapi uvicorn python-dotenv google-generativeai qdrant-client
   ```

2. **Environment Setup**:
   Create a `.env` file with the required environment variables:
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   QDRANT_API_KEY=your_qdrant_api_key
   QDRANT_HOST=your_qdrant_host_url
   COHERE_API_KEY=your_cohere_api_key
   ```

3. **Run the API Server**:
   ```bash
   python api.py
   ```

## Usage

### Starting the Server
```bash
uvicorn api:app --reload --port 8000
```

### API Endpoints

#### Chat Endpoint
- **URL**: `POST /chat`
- **Description**: Process user queries with RAG system
- **Request Body**:
  ```json
  {
    "query": "Your question here",
    "selected_text": "Optional selected text for context",
    "conversation_id": "Optional conversation ID",
    "stream": false
  }
  ```
- **Response**:
  ```json
  {
    "response": "Answer to your question",
    "sources": [
      {
        "url": "https://source-url.com",
        "title": "Source Title",
        "relevance_score": 0.85
      }
    ],
    "conversation_id": "conv_12345"
  }
  ```

#### Health Check
- **URL**: `GET /health`
- **Description**: Check API health status
- **Response**:
  ```json
  {
    "status": "healthy",
    "timestamp": "2025-12-27T23:59:59Z",
    "version": "1.0.0",
    "dependencies": {
      "qdrant": "connected"
    }
  }
  ```

## Testing

Run the following to test the API locally:

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is Physical AI?"}'
```