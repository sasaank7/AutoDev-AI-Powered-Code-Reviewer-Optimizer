"""
Benchmarking Script
Compare AutoDev's performance against baseline tools and metrics
"""

import logging
import time
import json
from typing import Dict, Any, List
from pathlib import Path
import asyncio

from ..services.llm.orchestrator import AnalysisOrchestrator
from ..services.analysis.code_analyzer import CodeAnalyzer
from ..backend.core.schemas import AnalysisType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Benchmark:
    """
    Benchmarking suite for AutoDev
    """

    def __init__(self):
        """Initialize benchmark suite"""
        self.code_analyzer = CodeAnalyzer()
        self.orchestrator = AnalysisOrchestrator()
        self.results = []

    async def run_benchmark(
        self,
        test_cases: List[Dict[str, Any]],
        analysis_types: List[AnalysisType] = None
    ) -> Dict[str, Any]:
        """
        Run benchmark on test cases

        Args:
            test_cases: List of test cases with code and metadata
            analysis_types: Types of analysis to run

        Returns:
            Benchmark results
        """
        if analysis_types is None:
            analysis_types = [AnalysisType.GENERAL_REVIEW]

        logger.info(f"Starting benchmark with {len(test_cases)} test cases")

        results = {
            "summary": {
                "total_cases": len(test_cases),
                "total_analyses": len(test_cases) * len(analysis_types),
                "start_time": time.time()
            },
            "test_results": []
        }

        for test_case in test_cases:
            case_results = await self._benchmark_test_case(
                test_case,
                analysis_types
            )
            results["test_results"].append(case_results)

        # Calculate aggregate metrics
        results["summary"]["end_time"] = time.time()
        results["summary"]["total_time"] = results["summary"]["end_time"] - results["summary"]["start_time"]
        results["aggregate_metrics"] = self._calculate_aggregate_metrics(results["test_results"])

        logger.info(f"Benchmark completed in {results['summary']['total_time']:.2f}s")

        return results

    async def _benchmark_test_case(
        self,
        test_case: Dict[str, Any],
        analysis_types: List[AnalysisType]
    ) -> Dict[str, Any]:
        """Benchmark a single test case"""

        code = test_case["code"]
        language = test_case.get("language", "python")
        name = test_case.get("name", "Unknown")

        logger.info(f"Benchmarking: {name}")

        result = {
            "name": name,
            "language": language,
            "analyses": {}
        }

        # Run static analysis (baseline)
        start_time = time.time()
        static_metrics = self.code_analyzer.analyze(code, language)
        static_time = time.time() - start_time

        result["static_analysis"] = {
            "metrics": static_metrics,
            "time": static_time
        }

        # Run AI analysis for each type
        for analysis_type in analysis_types:
            start_time = time.time()

            try:
                ai_result = await self.orchestrator.analyze(
                    code=code,
                    language=language,
                    analysis_type=analysis_type,
                    static_metrics=static_metrics
                )

                analysis_time = time.time() - start_time

                result["analyses"][analysis_type.value] = {
                    "result": ai_result,
                    "time": analysis_time,
                    "status": "success"
                }

            except Exception as e:
                logger.error(f"Error in {analysis_type.value} analysis: {e}")
                result["analyses"][analysis_type.value] = {
                    "error": str(e),
                    "time": 0,
                    "status": "failed"
                }

        return result

    def _calculate_aggregate_metrics(
        self,
        test_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate aggregate metrics across all test cases"""

        metrics = {
            "average_static_analysis_time": 0,
            "average_ai_analysis_time": {},
            "success_rate": {},
            "total_issues_found": 0,
            "complexity_metrics": {
                "average_complexity": 0,
                "average_loc": 0,
                "average_maintainability": 0
            }
        }

        # Calculate averages
        total_cases = len(test_results)

        if total_cases == 0:
            return metrics

        # Static analysis times
        static_times = [r["static_analysis"]["time"] for r in test_results]
        metrics["average_static_analysis_time"] = sum(static_times) / len(static_times)

        # AI analysis times and success rates
        analysis_types = set()
        for result in test_results:
            analysis_types.update(result["analyses"].keys())

        for analysis_type in analysis_types:
            times = []
            successes = 0
            total = 0

            for result in test_results:
                if analysis_type in result["analyses"]:
                    total += 1
                    analysis = result["analyses"][analysis_type]

                    if analysis["status"] == "success":
                        successes += 1
                        times.append(analysis["time"])

            if times:
                metrics["average_ai_analysis_time"][analysis_type] = sum(times) / len(times)

            if total > 0:
                metrics["success_rate"][analysis_type] = (successes / total) * 100

        # Complexity metrics
        complexities = []
        locs = []
        maintainabilities = []

        for result in test_results:
            static = result["static_analysis"]["metrics"]

            if "cyclomatic_complexity" in static:
                complexities.append(static["cyclomatic_complexity"])

            if "lines_of_code" in static:
                locs.append(static["lines_of_code"])

            if "maintainability_index" in static:
                maintainabilities.append(static["maintainability_index"])

        if complexities:
            metrics["complexity_metrics"]["average_complexity"] = sum(complexities) / len(complexities)

        if locs:
            metrics["complexity_metrics"]["average_loc"] = sum(locs) / len(locs)

        if maintainabilities:
            metrics["complexity_metrics"]["average_maintainability"] = sum(maintainabilities) / len(maintainabilities)

        return metrics

    def compare_with_baseline(
        self,
        autodev_results: Dict[str, Any],
        baseline_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Compare AutoDev results with baseline tool results

        Args:
            autodev_results: Results from AutoDev
            baseline_results: Results from baseline tool (e.g., pylint, flake8)

        Returns:
            Comparison report
        """

        comparison = {
            "autodev": {
                "issues_found": 0,
                "processing_time": 0
            },
            "baseline": {
                "issues_found": 0,
                "processing_time": 0
            },
            "improvement": {}
        }

        # Extract metrics from AutoDev
        if "test_results" in autodev_results:
            for result in autodev_results["test_results"]:
                for analysis_type, analysis in result["analyses"].items():
                    if analysis["status"] == "success":
                        comparison["autodev"]["processing_time"] += analysis["time"]

                        # Count issues
                        if "issues" in analysis.get("result", {}):
                            comparison["autodev"]["issues_found"] += len(analysis["result"]["issues"])

        # Extract metrics from baseline
        comparison["baseline"]["issues_found"] = baseline_results.get("total_issues", 0)
        comparison["baseline"]["processing_time"] = baseline_results.get("processing_time", 0)

        # Calculate improvements
        if comparison["baseline"]["issues_found"] > 0:
            improvement_pct = (
                (comparison["autodev"]["issues_found"] - comparison["baseline"]["issues_found"])
                / comparison["baseline"]["issues_found"] * 100
            )
            comparison["improvement"]["issues_detected"] = f"{improvement_pct:+.1f}%"
        else:
            comparison["improvement"]["issues_detected"] = "N/A"

        if comparison["baseline"]["processing_time"] > 0:
            time_diff_pct = (
                (comparison["autodev"]["processing_time"] - comparison["baseline"]["processing_time"])
                / comparison["baseline"]["processing_time"] * 100
            )
            comparison["improvement"]["processing_time"] = f"{time_diff_pct:+.1f}%"
        else:
            comparison["improvement"]["processing_time"] = "N/A"

        return comparison

    def save_results(self, results: Dict[str, Any], output_path: str):
        """Save benchmark results to file"""
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)

        logger.info(f"Results saved to {output_path}")

    def generate_report(self, results: Dict[str, Any]) -> str:
        """Generate a human-readable report"""

        report = []
        report.append("=" * 80)
        report.append("AutoDev Benchmark Report")
        report.append("=" * 80)
        report.append("")

        # Summary
        summary = results["summary"]
        report.append("Summary:")
        report.append(f"  Total Test Cases: {summary['total_cases']}")
        report.append(f"  Total Analyses: {summary['total_analyses']}")
        report.append(f"  Total Time: {summary['total_time']:.2f}s")
        report.append("")

        # Aggregate metrics
        agg = results["aggregate_metrics"]
        report.append("Aggregate Metrics:")
        report.append(f"  Average Static Analysis Time: {agg['average_static_analysis_time']:.4f}s")
        report.append("")

        report.append("  AI Analysis Times:")
        for analysis_type, avg_time in agg["average_ai_analysis_time"].items():
            success_rate = agg["success_rate"].get(analysis_type, 0)
            report.append(f"    {analysis_type}: {avg_time:.4f}s (Success Rate: {success_rate:.1f}%)")
        report.append("")

        report.append("  Complexity Metrics:")
        complexity = agg["complexity_metrics"]
        report.append(f"    Average Cyclomatic Complexity: {complexity['average_complexity']:.2f}")
        report.append(f"    Average Lines of Code: {complexity['average_loc']:.0f}")
        report.append(f"    Average Maintainability Index: {complexity['average_maintainability']:.2f}")
        report.append("")

        report.append("=" * 80)

        return "\n".join(report)


# Example test cases
SAMPLE_TEST_CASES = [
    {
        "name": "Simple function with issues",
        "language": "python",
        "code": """
def calculate_sum(numbers):
    total = 0
    for i in range(len(numbers)):
        total = total + numbers[i]
    return total
"""
    },
    {
        "name": "Function with complexity",
        "language": "python",
        "code": """
def process_data(data):
    result = []
    for item in data:
        if item > 0:
            if item % 2 == 0:
                result.append(item * 2)
            else:
                result.append(item * 3)
        else:
            if item < -10:
                result.append(0)
            else:
                result.append(item)
    return result
"""
    }
]


async def main():
    """Run example benchmark"""
    benchmark = Benchmark()

    results = await benchmark.run_benchmark(
        SAMPLE_TEST_CASES,
        [AnalysisType.GENERAL_REVIEW, AnalysisType.PERFORMANCE]
    )

    # Print report
    report = benchmark.generate_report(results)
    print(report)

    # Save results
    benchmark.save_results(results, "./benchmark_results.json")


if __name__ == "__main__":
    asyncio.run(main())
