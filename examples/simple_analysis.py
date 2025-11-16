"""
Simple example demonstrating how to use AutoDev programmatically
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path to import autodev
sys.path.insert(0, str(Path(__file__).parent.parent))

from autodev.services.llm.orchestrator import AnalysisOrchestrator
from autodev.services.analysis.code_analyzer import CodeAnalyzer
from autodev.backend.core.schemas import AnalysisType


async def analyze_code_snippet():
    """Example: Analyze a code snippet"""

    # Sample code with issues
    code = """
def calculate_sum(numbers):
    total = 0
    for i in range(len(numbers)):
        total = total + numbers[i]
    return total

def find_max(items):
    max_val = items[0]
    for i in range(len(items)):
        if items[i] > max_val:
            max_val = items[i]
    return max_val
"""

    print("=" * 80)
    print("AutoDev - Code Analysis Example")
    print("=" * 80)
    print("\nAnalyzing code snippet...\n")

    # Step 1: Static Analysis
    print("Step 1: Running static analysis...")
    analyzer = CodeAnalyzer()
    static_metrics = analyzer.analyze(code, "python")

    print(f"✓ Lines of Code: {static_metrics.get('lines_of_code', 0)}")
    print(f"✓ Functions: {len(static_metrics.get('functions', []))}")
    print(f"✓ Cyclomatic Complexity: {static_metrics.get('cyclomatic_complexity', 0)}")
    print(f"✓ Maintainability Index: {static_metrics.get('maintainability_index', 0):.2f}")
    print()

    # Step 2: AI-Powered Analysis
    print("Step 2: Running AI analysis...")
    orchestrator = AnalysisOrchestrator()

    result = await orchestrator.analyze(
        code=code,
        language="python",
        analysis_type=AnalysisType.GENERAL_REVIEW,
        file_path="example.py",
        static_metrics=static_metrics
    )

    print("✓ Analysis complete!")
    print()

    # Step 3: Display Results
    print("=" * 80)
    print("RESULTS")
    print("=" * 80)
    print()

    # Display issues
    if "issues" in result:
        print(f"Found {len(result['issues'])} issues:")
        print()

        for i, issue in enumerate(result['issues'], 1):
            print(f"{i}. [{issue.get('severity', 'unknown').upper()}] {issue.get('title', 'Issue')}")
            print(f"   Line: {issue.get('line_number', 'N/A')}")
            print(f"   Type: {issue.get('type', 'unknown')}")
            print(f"   Description: {issue.get('description', '')}")
            print(f"   Recommendation: {issue.get('recommendation', '')}")
            print()

    # Display summary
    if "summary" in result:
        print("Summary:")
        print(f"  {result['summary']}")
        print()

    if "overall_quality_score" in result:
        score = result["overall_quality_score"]
        print(f"Overall Quality Score: {score}/100")

        if score >= 80:
            print("  ✓ Excellent code quality!")
        elif score >= 60:
            print("  ⚠ Good code, but room for improvement")
        else:
            print("  ⚠ Significant improvements needed")

    print()
    print("=" * 80)


async def compare_performance():
    """Example: Compare before and after refactoring"""

    before = """
def process_items(items):
    result = []
    for i in range(len(items)):
        if items[i] > 0:
            result.append(items[i] * 2)
    return result
"""

    after = """
def process_items(items):
    return [item * 2 for item in items if item > 0]
"""

    print("\n" + "=" * 80)
    print("Performance Comparison Example")
    print("=" * 80)
    print()

    analyzer = CodeAnalyzer()

    before_metrics = analyzer.analyze(before, "python")
    after_metrics = analyzer.analyze(after, "python")

    print("Before Refactoring:")
    print(f"  LOC: {before_metrics.get('lines_of_code', 0)}")
    print(f"  Complexity: {before_metrics.get('cyclomatic_complexity', 0)}")
    print()

    print("After Refactoring:")
    print(f"  LOC: {after_metrics.get('lines_of_code', 0)}")
    print(f"  Complexity: {after_metrics.get('cyclomatic_complexity', 0)}")
    print()

    # Calculate improvements
    loc_reduction = (
        (before_metrics.get('lines_of_code', 0) - after_metrics.get('lines_of_code', 0))
        / before_metrics.get('lines_of_code', 1) * 100
    )

    print(f"Improvement: {loc_reduction:.1f}% reduction in LOC")
    print()


async def main():
    """Run all examples"""

    print("\n🚀 AutoDev Examples\n")

    try:
        # Example 1: Basic analysis
        await analyze_code_snippet()

        # Example 2: Performance comparison
        await compare_performance()

        print("=" * 80)
        print("✓ All examples completed successfully!")
        print("=" * 80)
        print()

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you have:")
        print("  1. Set up your .env file with API keys")
        print("  2. Installed all dependencies (pip install -r requirements.txt)")
        print()


if __name__ == "__main__":
    asyncio.run(main())
