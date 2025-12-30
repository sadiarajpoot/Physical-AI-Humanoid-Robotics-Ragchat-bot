# Data Model: OpenAI Agent with RAG Retrieval

## Entities

### Agent
- **Purpose**: Core autonomous agent that processes user queries and generates responses
- **Attributes**:
  - id: unique identifier for the agent instance
  - name: display name for the agent
  - system_prompt: instructions that define the agent's behavior and constraints
  - tools: list of available tools (currently just the retrieval tool)
  - conversation_history: maintained context for multi-turn conversations

### RetrievalTool
- **Purpose**: Function that connects to Qdrant to retrieve relevant content based on user queries
- **Attributes**:
  - name: identifier for the tool ("qdrant_retrieval")
  - description: explanation of what the tool does
  - parameters: query (string), top_k (number of results)
  - return_format: list of passages with content, source, and relevance score

### Query
- **Purpose**: User input that triggers the agent's response
- **Attributes**:
  - text: the natural language query from the user
  - timestamp: when the query was submitted
  - conversation_id: reference to the conversation thread

### Response
- **Purpose**: Agent's output in response to a user query
- **Attributes**:
  - text: the agent's response text
  - sources: list of retrieved passages used to generate the response
  - confidence: measure of how well the response addresses the query
  - timestamp: when the response was generated

### RetrievedPassage
- **Purpose**: Content retrieved from Qdrant that supports the agent's response
- **Attributes**:
  - content: the text content from the textbook
  - source_url: where in the textbook the content originated
  - similarity_score: how relevant the passage is to the query
  - metadata: additional context like chapter, section, etc.

## Relationships
- Agent has many Conversations
- Conversation has many Queries and Responses (in chronological order)
- Response uses many RetrievedPassages to support its content
- RetrievalTool returns many RetrievedPassages based on Query

## Validation Rules
- All responses must cite at least one RetrievedPassage
- RetrievedPassages must have a minimum similarity_score threshold
- Query text cannot be empty or consist only of whitespace
- Agent must not generate content that contradicts the retrieved passages