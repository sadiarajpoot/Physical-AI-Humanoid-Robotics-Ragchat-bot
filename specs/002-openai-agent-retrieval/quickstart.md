# Quickstart Guide: OpenAI Agent with RAG Retrieval

## Prerequisites

- Python 3.14 or higher
- OpenAI API key
- Cohere API key
- Qdrant API key and host URL
- Book embeddings already ingested in Qdrant

## Setup

1. **Install required packages**:
   ```bash
   pip install openai cohere qdrant-client python-dotenv
   ```

2. **Set up environment variables**:
   Create a `.env` file with:
   ```
   OPENAI_API_KEY=your_openai_api_key
   COHERE_API_KEY=your_cohere_api_key
   QDRANT_API_KEY=your_qdrant_api_key
   QDRANT_HOST=your_qdrant_host_url
   ```

3. **Verify Qdrant connection**:
   Ensure your book embeddings are already stored in Qdrant under the `book_embeddings` collection.

## Usage

### Interactive Mode
```bash
python agent.py
```
This starts an interactive CLI session where you can ask questions about the Physical AI & Humanoid Robotics textbook.

### Single Query Mode
```bash
python agent.py --query "What is Physical AI?"
```

### Test Mode
```bash
python agent.py --test
```
Runs a series of test queries to validate the agent's functionality.

## Example Queries

- "What is Physical AI?"
- "Explain humanoid robotics systems"
- "How does ROS 2 work?"
- "What are the applications of machine learning in robotics?"

## Expected Output

The agent will respond with answers grounded in the textbook content, citing the sources used to generate the response.

Example:
```
Agent: Physical AI is a field that combines artificial intelligence with physical systems...
Sources:
- https://physical-ai-humanoid-robotics-textb-seven-lime.vercel.app/docs/overview/what-is-physical-ai
```

## Troubleshooting

- If you get API key errors, verify your environment variables
- If no results are returned, check that the book embeddings are properly stored in Qdrant
- If responses seem unrelated to queries, verify the Cohere and Qdrant connections