#!/usr/bin/env python3
"""
Main entry point for the RAG Pipeline: Retrieve extracted data and test end-to-end functionality.

This script orchestrates the complete RAG pipeline testing process:
1. Initializes the retriever with Qdrant and Cohere clients
2. Runs comprehensive tests on retrieval functionality
3. Evaluates the relevance and accuracy of results
4. Provides detailed reports on system performance
"""
import os
import sys
import argparse
import logging
from retriever import RAGRetriever
from tester import RAGTester
from utils import validate_environment, sanitize_input

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """
    Main function to execute the RAG pipeline tests.
    """
    parser = argparse.ArgumentParser(description='RAG Pipeline: Retrieve extracted data and test end-to-end functionality')
    parser.add_argument('--query', type=str, help='Single query to test')
    parser.add_argument('--top-k', type=int, default=5, help='Number of results to retrieve (default: 5)')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose logging')
    parser.add_argument('--test-mode', choices=['single', 'comprehensive'], default='comprehensive',
                        help='Test mode: single query or comprehensive test suite (default: comprehensive)')

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Validate environment variables
    logger.info("Validating environment variables...")
    env_validation = validate_environment()

    missing_vars = [var for var, is_set in env_validation.items() if not is_set]
    if missing_vars:
        logger.error(f"Missing required environment variables: {missing_vars}")
        logger.error("Please set QDRANT_HOST, QDRANT_API_KEY, and COHERE_API_KEY environment variables.")
        sys.exit(1)

    logger.info("Environment validation passed.")

    try:
        # Initialize the RAG retriever
        logger.info("Initializing RAG Retriever...")
        retriever = RAGRetriever()
        logger.info("RAG Retriever initialized successfully.")

        if args.test_mode == 'single':
            # Execute a single query
            if not args.query:
                logger.error("--query argument is required in single test mode")
                sys.exit(1)

            sanitized_query = sanitize_input(args.query)
            logger.info(f"Executing single query: '{sanitized_query}'")

            results = retriever.query_embeddings(sanitized_query, top_k=args.top_k)

            print(f"\nResults for query: '{sanitized_query}'")
            print(f"Retrieved {len(results)} results:")

            for i, result in enumerate(results, 1):
                print(f"\n{i}. Similarity Score: {result['similarity_score']:.3f}")
                print(f"   Content: {result['content'][:200]}...")
                print(f"   Source: {result['source_url']}")

        else:
            # Run comprehensive test suite
            logger.info("Starting comprehensive test suite...")
            tester = RAGTester(retriever)
            results = tester.run_complete_test_suite()

            # Output summary
            overall_success = results["overall_success"]
            query_results = results["query_results"]

            print("\n" + "="*60)
            print("COMPREHENSIVE TEST SUITE SUMMARY")
            print("="*60)
            print(f"Total Queries: {query_results['total_queries']}")
            print(f"Successful Queries: {query_results['successful_queries']}")
            print(f"Failed Queries: {query_results['failed_queries']}")
            print(f"Relevance Percentage: {query_results['relevance_percentage']:.2f}%")
            print(f"Average Similarity Score: {query_results['average_similarity_score']:.3f}")
            print(f"Overall Success: {'✅ PASS' if overall_success else '❌ FAIL'}")

            if overall_success:
                print("\n🎉 All tests completed successfully! RAG pipeline is functioning as expected.")
                sys.exit(0)
            else:
                print("\n⚠️  Some tests failed. Please review the detailed report above.")
                sys.exit(1)

    except Exception as e:
        logger.error(f"Error during RAG pipeline execution: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()