"""
End-to-end testing functionality for the RAG pipeline.

This module tests the complete retrieval pipeline and evaluates the relevance
of results for the book content.
"""
import os
import json
from typing import List, Dict, Any, Tuple
from retriever import RAGRetriever
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGTester:
    """
    Class to handle end-to-end testing of the RAG pipeline.
    """

    def __init__(self, retriever: RAGRetriever):
        """
        Initialize the RAG tester with a retriever instance.

        Args:
            retriever: Instance of RAGRetriever to test
        """
        self.retriever = retriever
        self.test_results = []

    def run_test_queries(self) -> Dict[str, Any]:
        """
        Run a series of test queries to evaluate the RAG pipeline.

        Returns:
            Dictionary containing test results and metrics
        """
        # Define test queries covering different aspects of the book content
        test_queries = [
            {
                "query": "What is Physical AI?",
                "expected_topic": "foundations",
                "description": "Basic concept of Physical AI"
            },
            {
                "query": "Humanoid robotics systems and their applications",
                "expected_topic": "humanoid systems",
                "description": "Humanoid robotics concepts"
            },
            {
                "query": "ROS 2 fundamentals for robotics development",
                "expected_topic": "ROS fundamentals",
                "description": "ROS 2 basics"
            },
            {
                "query": "Sensor integration in humanoid robots",
                "expected_topic": "sensors and perception",
                "description": "Sensors and perception"
            },
            {
                "query": "Machine learning in robotics intelligence",
                "expected_topic": "AI and control",
                "description": "Intelligence and control"
            }
        ]

        results = {
            "total_queries": len(test_queries),
            "successful_queries": 0,
            "failed_queries": 0,
            "average_response_time": 0.0,
            "average_similarity_score": 0.0,
            "relevance_percentage": 0.0,
            "detailed_results": []
        }

        successful_scores = []
        relevance_count = 0

        for i, test_query in enumerate(test_queries, 1):
            print(f"\nRunning test {i}/{len(test_queries)}: {test_query['description']}")
            print(f"Query: '{test_query['query']}'")

            try:
                # Execute the query
                query_results = self.retriever.query_embeddings(
                    query_text=test_query['query'],
                    top_k=3
                )

                if query_results:
                    results["successful_queries"] += 1

                    # Calculate average similarity score for this query
                    avg_score = sum(r['similarity_score'] for r in query_results) / len(query_results)
                    successful_scores.append(avg_score)

                    print(f"  Retrieved {len(query_results)} results")
                    print(f"  Average similarity score: {avg_score:.3f}")

                    # Manual evaluation placeholder - in real scenario, this would be human evaluation
                    # For now, we'll consider results with score > 0.3 as relevant
                    relevant_results = [r for r in query_results if r['similarity_score'] > 0.3]
                    query_relevance = len(relevant_results) / len(query_results) if query_results else 0

                    if query_relevance > 0.5:  # If majority of results are relevant
                        relevance_count += 1

                    # Add to detailed results
                    detailed_result = {
                        "query": test_query['query'],
                        "expected_topic": test_query['expected_topic'],
                        "results_count": len(query_results),
                        "average_score": avg_score,
                        "relevant_count": len(relevant_results),
                        "relevance_ratio": query_relevance,
                        "top_result": query_results[0] if query_results else None
                    }
                    results["detailed_results"].append(detailed_result)

                    # Print top result for quick verification
                    top_result = query_results[0]
                    print(f"  Top result: {top_result['content'][:100]}...")
                    print(f"  Source: {top_result['source_url']}")
                else:
                    results["failed_queries"] += 1
                    print(f"  No results returned for query: {test_query['query']}")

            except Exception as e:
                results["failed_queries"] += 1
                logger.error(f"Error executing query '{test_query['query']}': {e}")

        # Calculate final metrics
        if successful_scores:
            results["average_similarity_score"] = sum(successful_scores) / len(successful_scores)

        if results["total_queries"] > 0:
            results["relevance_percentage"] = (relevance_count / results["total_queries"]) * 100

        return results

    def test_metadata_filtering(self) -> Dict[str, Any]:
        """
        Test the metadata filtering functionality.

        Returns:
            Dictionary containing metadata filtering test results
        """
        print("\nTesting metadata filtering functionality...")

        results = {
            "test_passed": False,
            "results_count": 0,
            "filtered_correctly": False,
            "error": None
        }

        try:
            # Test filtering by a specific URL
            sample_url = "https://physical-ai-humanoid-robotics-textb-seven-lime.vercel.app/docs/intro"
            query_results = self.retriever.query_embeddings(
                query_text="introduction to book",
                top_k=5,
                filters={"source_url": sample_url}
            )

            results["results_count"] = len(query_results)

            # Verify that all results come from the specified URL
            if query_results:
                all_from_filtered_url = all(
                    result['source_url'] == sample_url for result in query_results
                )
                results["filtered_correctly"] = all_from_filtered_url
                results["test_passed"] = all_from_filtered_url
                print(f"  Filter test passed: {all_from_filtered_url}")
                print(f"  Retrieved {len(query_results)} results from {sample_url}")
            else:
                print(f"  No results found for URL: {sample_url}")
                results["test_passed"] = False

        except Exception as e:
            results["error"] = str(e)
            logger.error(f"Error in metadata filtering test: {e}")

        return results

    def test_context_reconstruction(self) -> Dict[str, Any]:
        """
        Test the context reconstruction functionality.

        Returns:
            Dictionary containing context reconstruction test results
        """
        print("\nTesting context reconstruction functionality...")

        results = {
            "test_passed": False,
            "reconstructed_count": 0,
            "error": None
        }

        try:
            # First, get some chunks to reconstruct context for
            sample_query_results = self.retriever.query_embeddings(
                query_text="physical ai fundamentals",
                top_k=3
            )

            if sample_query_results:
                # Extract chunk IDs
                chunk_ids = [result['chunk_id'] for result in sample_query_results]
                print(f"  Attempting to reconstruct context for {len(chunk_ids)} chunks")

                # Reconstruct context
                reconstructed_contexts = self.retriever.reconstruct_context(chunk_ids)

                results["reconstructed_count"] = len(reconstructed_contexts)
                results["test_passed"] = len(reconstructed_contexts) > 0

                print(f"  Successfully reconstructed context for {len(reconstructed_contexts)} chunks")
                if reconstructed_contexts:
                    print(f"  Sample reconstructed content: {reconstructed_contexts[0]['content'][:100]}...")
            else:
                print("  No chunks available for context reconstruction test")

        except Exception as e:
            results["error"] = str(e)
            logger.error(f"Error in context reconstruction test: {e}")

        return results

    def generate_evaluation_report(self, test_results: Dict[str, Any],
                                   metadata_results: Dict[str, Any],
                                   context_results: Dict[str, Any]) -> str:
        """
        Generate a comprehensive evaluation report.

        Args:
            test_results: Results from the main test queries
            metadata_results: Results from metadata filtering test
            context_results: Results from context reconstruction test

        Returns:
            Formatted evaluation report as a string
        """
        report = []
        report.append("RAG PIPELINE EVALUATION REPORT")
        report.append("=" * 50)
        report.append("")

        # Overall test results
        report.append("MAIN QUERY TESTS:")
        report.append(f"- Total queries: {test_results['total_queries']}")
        report.append(f"- Successful queries: {test_results['successful_queries']}")
        report.append(f"- Failed queries: {test_results['failed_queries']}")
        report.append(f"- Relevance percentage: {test_results['relevance_percentage']:.2f}%")
        report.append(f"- Average similarity score: {test_results['average_similarity_score']:.3f}")
        report.append("")

        # Relevance assessment
        if test_results['relevance_percentage'] >= 80:
            report.append("✅ RELEVANCE ASSESSMENT: PASSED (>80% relevant)")
        else:
            report.append("❌ RELEVANCE ASSESSMENT: FAILED (<80% relevant)")

        # Metadata filtering test
        report.append("")
        report.append("METADATA FILTERING TEST:")
        report.append(f"- Test passed: {metadata_results['test_passed']}")
        report.append(f"- Results count: {metadata_results['results_count']}")
        report.append(f"- Filtered correctly: {metadata_results['filtered_correctly']}")
        if metadata_results['error']:
            report.append(f"- Error: {metadata_results['error']}")
        report.append("")

        # Context reconstruction test
        report.append("CONTEXT RECONSTRUCTION TEST:")
        report.append(f"- Test passed: {context_results['test_passed']}")
        report.append(f"- Reconstructed count: {context_results['reconstructed_count']}")
        if context_results['error']:
            report.append(f"- Error: {context_results['error']}")
        report.append("")

        # Final assessment
        report.append("FINAL ASSESSMENT:")
        all_tests_passed = (
            test_results['relevance_percentage'] >= 80 and
            metadata_results['test_passed'] and
            context_results['test_passed']
        )

        if all_tests_passed:
            report.append("✅ OVERALL RESULT: SUCCESS - All tests passed!")
            report.append("The RAG pipeline meets the success criteria.")
        else:
            report.append("❌ OVERALL RESULT: PARTIAL - Some tests failed")
            report.append("The RAG pipeline needs improvement in certain areas.")

        return "\n".join(report)

    def run_complete_test_suite(self) -> Dict[str, Any]:
        """
        Run the complete test suite and return comprehensive results.

        Returns:
            Dictionary containing all test results and evaluation
        """
        print("Starting complete RAG pipeline test suite...")
        print("=" * 60)

        # Run main query tests
        query_results = self.run_test_queries()

        # Run metadata filtering test
        metadata_results = self.test_metadata_filtering()

        # Run context reconstruction test
        context_results = self.test_context_reconstruction()

        # Generate evaluation report
        report = self.generate_evaluation_report(query_results, metadata_results, context_results)
        print("\n" + report)

        # Compile final results
        final_results = {
            "query_results": query_results,
            "metadata_results": metadata_results,
            "context_results": context_results,
            "evaluation_report": report,
            "overall_success": (
                query_results['relevance_percentage'] >= 80 and
                metadata_results['test_passed'] and
                context_results['test_passed']
            )
        }

        return final_results


def main():
    """
    Main function to run the end-to-end tests.
    """
    print("Initializing RAG Tester...")

    try:
        # Initialize the retriever
        retriever = RAGRetriever()

        # Initialize the tester
        tester = RAGTester(retriever)

        # Run the complete test suite
        results = tester.run_complete_test_suite()

        # Save results to a file
        output_file = "test_results.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)

        print(f"\nTest results saved to {output_file}")

        # Return success status
        if results["overall_success"]:
            print("\n🎉 All tests completed successfully! RAG pipeline is functioning as expected.")
            return True
        else:
            print("\n⚠️  Some tests failed. Please review the evaluation report above.")
            return False

    except Exception as e:
        logger.error(f"Error during RAG testing: {e}")
        raise


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)