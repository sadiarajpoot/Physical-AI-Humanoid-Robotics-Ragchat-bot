"""
Utility functions for the RAG pipeline evaluation and context reconstruction.
"""
from typing import List, Dict, Any
import re


def calculate_relevance_score(query: str, result_content: str) -> float:
    """
    Calculate a basic relevance score based on keyword overlap.

    Args:
        query: The original query text
        result_content: The retrieved content to evaluate

    Returns:
        Float between 0 and 1 representing relevance score
    """
    # Simple token-based overlap calculation
    query_tokens = set(re.findall(r'\b\w+\b', query.lower()))
    content_tokens = set(re.findall(r'\b\w+\b', result_content.lower()))

    if not query_tokens:
        return 0.0

    intersection = query_tokens.intersection(content_tokens)
    overlap_score = len(intersection) / len(query_tokens)

    # Boost score if key terms appear in the content
    key_terms = ['physical ai', 'humanoid', 'robotics', 'ai', 'machine learning', 'sensor', 'control', 'motion']
    term_bonus = 0.0
    content_lower = result_content.lower()

    for term in key_terms:
        if term in content_lower:
            term_bonus += 0.1

    # Ensure score doesn't exceed 1.0
    final_score = min(overlap_score + term_bonus, 1.0)

    return final_score


def extract_context_around_match(content: str, query: str, window_size: int = 100) -> str:
    """
    Extract context around the matching terms in the content.

    Args:
        content: The full content to extract context from
        query: The query terms to find in the content
        window_size: Number of characters before and after the match to include

    Returns:
        Extracted context string
    """
    # Find the position of the query terms in the content
    query_lower = query.lower()
    content_lower = content.lower()

    # Find the first occurrence of any word from the query
    query_words = re.findall(r'\b\w+\b', query_lower)

    best_position = -1
    for word in query_words:
        pos = content_lower.find(word)
        if pos != -1 and (best_position == -1 or pos < best_position):
            best_position = pos

    if best_position == -1:
        # If no match found, return first part of content
        return content[:min(window_size * 2, len(content))]

    # Calculate start and end positions
    start = max(0, best_position - window_size)
    end = min(len(content), best_position + len(query) + window_size)

    # Extract the context
    context = content[start:end]

    # Add ellipsis if we trimmed the content
    if start > 0:
        context = "..." + context
    if end < len(content):
        context = context + "..."

    return context


def evaluate_query_results(query: str, results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Evaluate a set of query results for relevance and quality.

    Args:
        query: The original query
        results: List of results returned by the retriever

    Returns:
        Dictionary with evaluation metrics
    """
    if not results:
        return {
            "total_results": 0,
            "relevant_results": 0,
            "relevance_percentage": 0.0,
            "average_similarity_score": 0.0,
            "average_calculated_relevance": 0.0
        }

    total_results = len(results)
    relevant_results = 0
    total_similarity_score = 0.0
    total_calculated_relevance = 0.0

    for result in results:
        # Calculate our own relevance score
        calculated_relevance = calculate_relevance_score(query, result['content'])

        # Check if result is considered relevant (> 0.3 threshold)
        if calculated_relevance > 0.3:
            relevant_results += 1

        total_similarity_score += result.get('similarity_score', 0.0)
        total_calculated_relevance += calculated_relevance

    average_similarity_score = total_similarity_score / total_results
    average_calculated_relevance = total_calculated_relevance / total_results
    relevance_percentage = (relevant_results / total_results) * 100

    return {
        "total_results": total_results,
        "relevant_results": relevant_results,
        "relevance_percentage": relevance_percentage,
        "average_similarity_score": average_similarity_score,
        "average_calculated_relevance": average_calculated_relevance
    }


def format_retrieved_results(results: List[Dict[str, Any]], query: str = None) -> str:
    """
    Format retrieved results in a human-readable way.

    Args:
        results: List of results to format
        query: Optional query for context-aware formatting

    Returns:
        Formatted string of results
    """
    if not results:
        return "No results found."

    formatted_output = []
    formatted_output.append(f"Found {len(results)} results:\n")

    for i, result in enumerate(results, 1):
        # Extract context around the match if query is provided
        context = result['content']
        if query:
            context = extract_context_around_match(result['content'], query)

        formatted_output.append(f"Result {i}:")
        formatted_output.append(f"  Similarity Score: {result.get('similarity_score', 0.0):.3f}")
        formatted_output.append(f"  Source: {result['source_url']}")
        formatted_output.append(f"  Content: {context}")
        formatted_output.append(f"  Chunk ID: {result['chunk_id']}")
        formatted_output.append("")

    return "\n".join(formatted_output)


def aggregate_metrics(test_results: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Aggregate metrics across multiple test queries.

    Args:
        test_results: List of evaluation results from multiple queries

    Returns:
        Dictionary with aggregated metrics
    """
    if not test_results:
        return {}

    total_queries = len(test_results)
    total_relevant_results = sum(r.get('relevant_results', 0) for r in test_results)
    total_results = sum(r.get('total_results', 0) for r in test_results)

    # Calculate average scores
    avg_similarity_scores = [r.get('average_similarity_score', 0.0) for r in test_results if r.get('average_similarity_score')]
    avg_calc_relevance = [r.get('average_calculated_relevance', 0.0) for r in test_results if r.get('average_calculated_relevance')]
    relevance_percentages = [r.get('relevance_percentage', 0.0) for r in test_results if r.get('relevance_percentage') is not None]

    aggregated = {
        "total_queries": total_queries,
        "total_results_processed": total_results,
        "total_relevant_results": total_relevant_results,
        "overall_relevance_percentage": (total_relevant_results / total_results * 100) if total_results > 0 else 0.0,
        "average_query_relevance_percentage": sum(relevance_percentages) / len(relevance_percentages) if relevance_percentages else 0.0,
        "average_similarity_score": sum(avg_similarity_scores) / len(avg_similarity_scores) if avg_similarity_scores else 0.0,
        "average_calculated_relevance": sum(avg_calc_relevance) / len(avg_calc_relevance) if avg_calc_relevance else 0.0
    }

    return aggregated


def validate_environment() -> Dict[str, bool]:
    """
    Validate that the required environment variables are set.

    Returns:
        Dictionary indicating which environment variables are available
    """
    import os

    env_vars = {
        "QDRANT_HOST": bool(os.getenv("QDRANT_HOST")),
        "QDRANT_API_KEY": bool(os.getenv("QDRANT_API_KEY")),
        "COHERE_API_KEY": bool(os.getenv("COHERE_API_KEY"))
    }

    return env_vars


def sanitize_input(text: str) -> str:
    """
    Sanitize input text to prevent injection attacks or other issues.

    Args:
        text: Input text to sanitize

    Returns:
        Sanitized text
    """
    # Remove potentially harmful characters or patterns
    sanitized = re.sub(r'[<>\\"\';]', '', text)
    return sanitized