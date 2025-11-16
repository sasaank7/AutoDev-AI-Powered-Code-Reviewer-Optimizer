"""
Code Analysis Service
Performs static analysis on code (AST parsing, complexity metrics, etc.)
"""

import ast
import logging
from typing import Dict, Any, Optional, List
import re

logger = logging.getLogger(__name__)


class CodeAnalyzer:
    """
    Static code analyzer
    Uses AST parsing and various metrics to analyze code quality
    """

    def __init__(self):
        """Initialize the code analyzer"""
        pass

    def analyze(self, code: str, language: str = "python") -> Dict[str, Any]:
        """
        Perform static analysis on code

        Args:
            code: Source code to analyze
            language: Programming language

        Returns:
            Dictionary containing analysis results
        """
        if language.lower() == "python":
            return self._analyze_python(code)
        elif language.lower() in ["javascript", "js", "typescript", "ts"]:
            return self._analyze_javascript(code)
        else:
            # For unsupported languages, return basic metrics
            return self._analyze_generic(code)

    def _analyze_python(self, code: str) -> Dict[str, Any]:
        """Analyze Python code using AST"""
        try:
            tree = ast.parse(code)

            # Calculate various metrics
            metrics = {
                "language": "python",
                "lines_of_code": len(code.split('\n')),
                "blank_lines": code.count('\n\n'),
                "comment_lines": self._count_python_comments(code),
                "functions": [],
                "classes": [],
                "imports": [],
                "cyclomatic_complexity": 0,
                "max_nesting_depth": 0,
                "issues": []
            }

            # Analyze AST nodes
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_info = self._analyze_python_function(node, code)
                    metrics["functions"].append(func_info)
                    metrics["cyclomatic_complexity"] += func_info["complexity"]

                elif isinstance(node, ast.ClassDef):
                    metrics["classes"].append({
                        "name": node.name,
                        "line": node.lineno,
                        "methods": len([n for n in node.body if isinstance(n, ast.FunctionDef)])
                    })

                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    metrics["imports"].append({
                        "line": node.lineno,
                        "module": getattr(node, 'module', None)
                    })

            # Calculate derived metrics
            total_lines = metrics["lines_of_code"]
            comment_lines = metrics["comment_lines"]
            metrics["comment_ratio"] = comment_lines / total_lines if total_lines > 0 else 0
            metrics["maintainability_index"] = self._calculate_maintainability_index(metrics)

            # Detect common issues
            metrics["issues"] = self._detect_python_issues(tree, code)

            return metrics

        except SyntaxError as e:
            logger.error(f"Syntax error in Python code: {e}")
            return {
                "language": "python",
                "error": f"Syntax error: {str(e)}",
                "lines_of_code": len(code.split('\n'))
            }

        except Exception as e:
            logger.error(f"Error analyzing Python code: {e}", exc_info=True)
            return {
                "language": "python",
                "error": str(e),
                "lines_of_code": len(code.split('\n'))
            }

    def _analyze_python_function(self, node: ast.FunctionDef, code: str) -> Dict[str, Any]:
        """Analyze a Python function"""
        # Calculate cyclomatic complexity (simplified)
        complexity = 1  # Base complexity

        for child in ast.walk(node):
            # Each decision point adds to complexity
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1

        # Count parameters
        num_params = len(node.args.args)

        # Calculate function length
        func_lines = node.end_lineno - node.lineno + 1 if hasattr(node, 'end_lineno') else 0

        return {
            "name": node.name,
            "line": node.lineno,
            "complexity": complexity,
            "num_parameters": num_params,
            "num_lines": func_lines,
            "has_docstring": ast.get_docstring(node) is not None
        }

    def _count_python_comments(self, code: str) -> int:
        """Count comment lines in Python code"""
        comment_count = 0
        in_multiline = False

        for line in code.split('\n'):
            stripped = line.strip()

            # Check for multiline string (docstring)
            if '"""' in stripped or "'''" in stripped:
                in_multiline = not in_multiline

            # Single line comment
            if stripped.startswith('#'):
                comment_count += 1
            # In multiline comment
            elif in_multiline:
                comment_count += 1

        return comment_count

    def _detect_python_issues(self, tree: ast.AST, code: str) -> List[Dict[str, Any]]:
        """Detect common Python code issues"""
        issues = []

        for node in ast.walk(tree):
            # Long function
            if isinstance(node, ast.FunctionDef):
                if hasattr(node, 'end_lineno'):
                    func_length = node.end_lineno - node.lineno
                    if func_length > 50:
                        issues.append({
                            "type": "code_smell",
                            "severity": "medium",
                            "line": node.lineno,
                            "message": f"Function '{node.name}' is too long ({func_length} lines)"
                        })

                # Too many parameters
                num_params = len(node.args.args)
                if num_params > 5:
                    issues.append({
                        "type": "code_smell",
                        "severity": "low",
                        "line": node.lineno,
                        "message": f"Function '{node.name}' has too many parameters ({num_params})"
                    })

            # Deep nesting
            # This is a simplified check - a full implementation would track nesting depth
            if isinstance(node, ast.If):
                # Count nested ifs
                nested_ifs = sum(1 for _ in ast.walk(node) if isinstance(_, ast.If))
                if nested_ifs > 3:
                    issues.append({
                        "type": "code_smell",
                        "severity": "medium",
                        "line": node.lineno,
                        "message": f"Deep nesting detected ({nested_ifs} levels)"
                    })

        return issues

    def _calculate_maintainability_index(self, metrics: Dict[str, Any]) -> float:
        """
        Calculate maintainability index
        Simplified version of the Halstead-based MI
        """
        try:
            loc = metrics["lines_of_code"]
            complexity = metrics["cyclomatic_complexity"]

            if loc == 0:
                return 100.0

            # Simplified MI formula
            # Real MI uses Halstead metrics, but this is a reasonable approximation
            mi = 171 - 5.2 * (complexity / len(metrics["functions"]) if metrics["functions"] else 1) - 0.23 * loc

            # Normalize to 0-100
            mi = max(0, min(100, mi))

            return round(mi, 2)

        except Exception:
            return 50.0  # Default medium maintainability

    def _analyze_javascript(self, code: str) -> Dict[str, Any]:
        """Analyze JavaScript/TypeScript code (basic)"""
        # For a full implementation, use a JS parser like esprima
        # This is a simplified version using regex

        metrics = {
            "language": "javascript",
            "lines_of_code": len(code.split('\n')),
            "comment_lines": self._count_js_comments(code),
            "functions": self._count_js_functions(code),
            "classes": self._count_js_classes(code)
        }

        metrics["comment_ratio"] = metrics["comment_lines"] / metrics["lines_of_code"]

        return metrics

    def _count_js_comments(self, code: str) -> int:
        """Count JavaScript comments"""
        single_line = len(re.findall(r'//.*', code))
        multi_line = len(re.findall(r'/\*[\s\S]*?\*/', code))
        return single_line + multi_line

    def _count_js_functions(self, code: str) -> int:
        """Count JavaScript functions"""
        # Count function declarations and arrow functions
        func_decl = len(re.findall(r'\bfunction\s+\w+\s*\(', code))
        arrow_func = len(re.findall(r'\w+\s*=\s*\([^)]*\)\s*=>', code))
        return func_decl + arrow_func

    def _count_js_classes(self, code: str) -> int:
        """Count JavaScript classes"""
        return len(re.findall(r'\bclass\s+\w+', code))

    def _analyze_generic(self, code: str) -> Dict[str, Any]:
        """Generic analysis for unsupported languages"""
        return {
            "language": "unknown",
            "lines_of_code": len(code.split('\n')),
            "blank_lines": code.count('\n\n'),
            "note": "Language-specific analysis not available"
        }


# Example usage
if __name__ == "__main__":
    analyzer = CodeAnalyzer()

    # Test Python code
    python_code = """
def calculate_sum(numbers):
    '''Calculate sum of numbers'''
    total = 0
    for i in range(len(numbers)):
        if numbers[i] > 0:
            total = total + numbers[i]
    return total

class Calculator:
    def add(self, a, b):
        return a + b
"""

    result = analyzer.analyze(python_code, "python")
    print("Analysis Result:")
    print(json.dumps(result, indent=2))
