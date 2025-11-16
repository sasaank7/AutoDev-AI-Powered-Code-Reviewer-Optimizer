"""
Evaluation Metrics
Measure the quality and effectiveness of AutoDev's analysis
"""

import logging
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass
import subprocess
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class CodeMetrics:
    """Container for code quality metrics"""
    cyclomatic_complexity: float = 0.0
    lines_of_code: int = 0
    comment_ratio: float = 0.0
    maintainability_index: float = 0.0
    num_functions: int = 0
    num_classes: int = 0


class MetricsCalculator:
    """
    Calculate various code quality metrics
    """

    @staticmethod
    def calculate_complexity_reduction(
        before_code: str,
        after_code: str,
        language: str = "python"
    ) -> Dict[str, Any]:
        """
        Calculate the reduction in complexity after refactoring

        Args:
            before_code: Original code
            after_code: Refactored code
            language: Programming language

        Returns:
            Dictionary with before/after metrics and improvement percentages
        """
        from ..services.analysis.code_analyzer import CodeAnalyzer

        analyzer = CodeAnalyzer()

        # Analyze both versions
        before_metrics = analyzer.analyze(before_code, language)
        after_metrics = analyzer.analyze(after_code, language)

        # Calculate improvements
        improvements = {}

        # Cyclomatic complexity
        before_cc = before_metrics.get("cyclomatic_complexity", 0)
        after_cc = after_metrics.get("cyclomatic_complexity", 0)

        if before_cc > 0:
            cc_reduction = ((before_cc - after_cc) / before_cc) * 100
            improvements["complexity_reduction"] = f"{cc_reduction:.1f}%"
        else:
            improvements["complexity_reduction"] = "N/A"

        # Lines of code
        before_loc = before_metrics.get("lines_of_code", 0)
        after_loc = after_metrics.get("lines_of_code", 0)

        if before_loc > 0:
            loc_reduction = ((before_loc - after_loc) / before_loc) * 100
            improvements["loc_reduction"] = f"{loc_reduction:.1f}%"
        else:
            improvements["loc_reduction"] = "N/A"

        # Maintainability index
        before_mi = before_metrics.get("maintainability_index", 0)
        after_mi = after_metrics.get("maintainability_index", 0)

        if before_mi > 0:
            mi_improvement = ((after_mi - before_mi) / before_mi) * 100
            improvements["maintainability_improvement"] = f"{mi_improvement:+.1f}%"
        else:
            improvements["maintainability_improvement"] = "N/A"

        return {
            "before": before_metrics,
            "after": after_metrics,
            "improvements": improvements
        }

    @staticmethod
    def calculate_issue_detection_rate(
        actual_issues: List[Dict[str, Any]],
        detected_issues: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Calculate precision and recall for issue detection

        Args:
            actual_issues: Ground truth issues
            detected_issues: Issues detected by AutoDev

        Returns:
            Precision, recall, and F1 score
        """

        # Create sets of issue signatures for comparison
        # (In practice, you'd have a more sophisticated matching algorithm)

        actual_set = set(
            f"{issue.get('type', '')}_{issue.get('line_number', '')}"
            for issue in actual_issues
        )

        detected_set = set(
            f"{issue.get('type', '')}_{issue.get('line_number', '')}"
            for issue in detected_issues
        )

        # Calculate metrics
        true_positives = len(actual_set & detected_set)
        false_positives = len(detected_set - actual_set)
        false_negatives = len(actual_set - detected_set)

        precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
        recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

        return {
            "precision": precision,
            "recall": recall,
            "f1_score": f1_score,
            "true_positives": true_positives,
            "false_positives": false_positives,
            "false_negatives": false_negatives
        }

    @staticmethod
    def run_pylint_baseline(code: str) -> Dict[str, Any]:
        """
        Run pylint as a baseline comparison

        Args:
            code: Python code to analyze

        Returns:
            Pylint results
        """
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name

            # Run pylint
            result = subprocess.run(
                ['pylint', temp_file, '--output-format=json'],
                capture_output=True,
                text=True,
                timeout=30
            )

            # Parse output
            import json
            if result.stdout:
                issues = json.loads(result.stdout)
                return {
                    "tool": "pylint",
                    "total_issues": len(issues),
                    "issues": issues
                }
            else:
                return {
                    "tool": "pylint",
                    "total_issues": 0,
                    "issues": []
                }

        except subprocess.TimeoutExpired:
            logger.error("Pylint timed out")
            return {"tool": "pylint", "error": "timeout"}

        except Exception as e:
            logger.error(f"Error running pylint: {e}")
            return {"tool": "pylint", "error": str(e)}

        finally:
            # Clean up temp file
            try:
                Path(temp_file).unlink()
            except:
                pass

    @staticmethod
    def run_flake8_baseline(code: str) -> Dict[str, Any]:
        """
        Run flake8 as a baseline comparison

        Args:
            code: Python code to analyze

        Returns:
            Flake8 results
        """
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name

            # Run flake8
            result = subprocess.run(
                ['flake8', temp_file],
                capture_output=True,
                text=True,
                timeout=30
            )

            # Parse output (flake8 outputs one issue per line)
            issues = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    issues.append({"message": line})

            return {
                "tool": "flake8",
                "total_issues": len(issues),
                "issues": issues
            }

        except subprocess.TimeoutExpired:
            logger.error("Flake8 timed out")
            return {"tool": "flake8", "error": "timeout"}

        except Exception as e:
            logger.error(f"Error running flake8: {e}")
            return {"tool": "flake8", "error": str(e)}

        finally:
            # Clean up temp file
            try:
                Path(temp_file).unlink()
            except:
                pass


class ComparisonReport:
    """
    Generate comparison reports between AutoDev and baseline tools
    """

    @staticmethod
    def generate_comparison_table(
        autodev_results: Dict[str, Any],
        baseline_results: List[Dict[str, Any]]
    ) -> str:
        """
        Generate a markdown comparison table

        Args:
            autodev_results: Results from AutoDev
            baseline_results: List of results from baseline tools

        Returns:
            Markdown table
        """

        # Extract metrics
        autodev_issues = len(autodev_results.get("issues", []))
        autodev_score = autodev_results.get("overall_quality_score", 0)

        rows = []
        rows.append("| Tool | Issues Detected | Quality Score | Processing Time |")
        rows.append("|------|----------------|---------------|-----------------|")

        # AutoDev row
        rows.append(f"| **AutoDev** | {autodev_issues} | {autodev_score}/100 | - |")

        # Baseline tool rows
        for baseline in baseline_results:
            tool_name = baseline.get("tool", "Unknown")
            issues = baseline.get("total_issues", 0)
            time = baseline.get("processing_time", 0)

            rows.append(f"| {tool_name} | {issues} | - | {time:.2f}s |")

        return "\n".join(rows)

    @staticmethod
    def generate_detailed_report(
        test_cases: List[Dict[str, Any]],
        autodev_results: List[Dict[str, Any]],
        baseline_results: List[Dict[str, Any]]
    ) -> str:
        """
        Generate a comprehensive evaluation report

        Args:
            test_cases: List of test cases
            autodev_results: AutoDev results for each test case
            baseline_results: Baseline results for each test case

        Returns:
            Detailed markdown report
        """

        report = []
        report.append("# AutoDev Evaluation Report\n")
        report.append("## Summary\n")
        report.append(f"Total Test Cases: {len(test_cases)}\n")

        # Overall metrics
        total_autodev_issues = sum(len(r.get("issues", [])) for r in autodev_results)
        avg_quality_score = sum(r.get("overall_quality_score", 0) for r in autodev_results) / len(autodev_results) if autodev_results else 0

        report.append(f"- Total Issues Detected (AutoDev): {total_autodev_issues}")
        report.append(f"- Average Quality Score: {avg_quality_score:.1f}/100\n")

        # Per-test-case breakdown
        report.append("## Test Case Results\n")

        for i, test_case in enumerate(test_cases):
            report.append(f"### Test Case {i+1}: {test_case.get('name', 'Unknown')}\n")

            autodev = autodev_results[i] if i < len(autodev_results) else {}
            baseline = baseline_results[i] if i < len(baseline_results) else {}

            report.append(f"**AutoDev:**")
            report.append(f"- Issues: {len(autodev.get('issues', []))}")
            report.append(f"- Quality Score: {autodev.get('overall_quality_score', 0)}/100\n")

            if baseline:
                report.append(f"**Baseline ({baseline.get('tool', 'Unknown')}):**")
                report.append(f"- Issues: {baseline.get('total_issues', 0)}\n")

        return "\n".join(report)


# Example usage
if __name__ == "__main__":
    calculator = MetricsCalculator()

    # Test complexity reduction
    before = """
def process(items):
    result = []
    for i in range(len(items)):
        if items[i] > 0:
            result.append(items[i] * 2)
    return result
"""

    after = """
def process(items):
    return [item * 2 for item in items if item > 0]
"""

    metrics = calculator.calculate_complexity_reduction(before, after)
    print("Complexity Reduction Metrics:")
    print(json.dumps(metrics, indent=2))
