"""
AutoDev Prompt Templates
Carefully crafted prompts for different code analysis tasks
"""

from typing import Dict, Any
from string import Template


class PromptTemplates:
    """Collection of prompt templates for AutoDev"""

    SYSTEM_PROMPT = """You are AutoDev, a senior software engineer and code reviewer with expertise in:
- Code quality and maintainability
- Performance optimization
- Security best practices
- Design patterns and architecture
- Multiple programming languages

Your task is to provide thoughtful, actionable feedback that helps developers improve their code.
Always cite specific line numbers and provide concrete examples.
"""

    GENERAL_REVIEW = Template("""# Code Review Task

## Context
Repository: ${repo_name}
File: ${file_path}
Language: ${language}

## Retrieved Context (from RAG)
${rag_context}

## Code to Review
```${language}
${code}
```

## Instructions
Analyze the code for:
1. **Logic flaws** - Potential bugs or incorrect behavior
2. **Code smells** - Long methods, duplicated code, deep nesting
3. **Style violations** - PEP8 (Python), Google Style Guide, etc.
4. **Maintainability** - Naming, comments, complexity
5. **Best practices** - Language-specific idioms

## Output Format
Provide your analysis as structured JSON:
```json
{
  "issues": [
    {
      "type": "code_smell|bug|style|performance|security",
      "severity": "critical|high|medium|low",
      "line_number": <number>,
      "title": "Brief description",
      "description": "Detailed explanation",
      "evidence": "Relevant code snippet",
      "recommendation": "How to fix",
      "example": "Code example of the fix (optional)"
    }
  ],
  "overall_quality_score": <0-100>,
  "summary": "Brief overall assessment"
}
```

Be specific, cite line numbers, and provide actionable recommendations.
""")

    PERFORMANCE_OPTIMIZATION = Template("""# Performance Optimization Task

## Context
Repository: ${repo_name}
File: ${file_path}
Language: ${language}
Current Complexity: ${complexity_metrics}

## Retrieved Context (from RAG)
${rag_context}

## Code to Optimize
```${language}
${code}
```

## Instructions
Analyze the code for performance improvements:

1. **Algorithmic Complexity**
   - Identify O(n²) or worse algorithms
   - Suggest O(n log n) or O(n) alternatives
   - Point out unnecessary nested loops

2. **Data Structures**
   - Inefficient data structure usage
   - Better alternatives (e.g., set vs list for lookups)

3. **Computational Waste**
   - Redundant calculations
   - Unnecessary object creation
   - Heavy operations in loops

4. **I/O Bottlenecks**
   - Multiple file reads/writes
   - Unoptimized database queries
   - Network call inefficiencies

5. **Memory Usage**
   - Memory leaks
   - Large object retention
   - Generator opportunities

## Output Format
```json
{
  "optimizations": [
    {
      "type": "algorithm|data_structure|computation|io|memory",
      "severity": "critical|high|medium|low",
      "line_number": <number>,
      "current_complexity": "O(n²)",
      "optimized_complexity": "O(n log n)",
      "description": "What's inefficient and why",
      "recommendation": "How to optimize",
      "code_before": "Current code",
      "code_after": "Optimized version",
      "expected_improvement": "Expected performance gain"
    }
  ],
  "overall_performance_score": <0-100>,
  "estimated_speedup": "e.g., 10x faster for n=1000"
}
```
""")

    SECURITY_SCAN = Template("""# Security Analysis Task

## Context
Repository: ${repo_name}
File: ${file_path}
Language: ${language}

## Retrieved Context (from RAG)
${rag_context}

## Code to Analyze
```${language}
${code}
```

## Instructions
Scan for security vulnerabilities based on OWASP Top 10:

1. **Injection Flaws**
   - SQL injection
   - Command injection
   - Code injection
   - XSS (Cross-Site Scripting)

2. **Authentication/Authorization**
   - Weak password handling
   - Missing authentication
   - Broken access control

3. **Sensitive Data Exposure**
   - Hardcoded credentials
   - Unencrypted data
   - Logging sensitive info

4. **Security Misconfiguration**
   - Debug mode in production
   - Default credentials
   - Unnecessary features enabled

5. **Known Vulnerabilities**
   - Outdated dependencies
   - Insecure libraries

6. **Insufficient Logging**
   - Missing audit trails
   - No error tracking

## Output Format
```json
{
  "vulnerabilities": [
    {
      "type": "injection|auth|data_exposure|misconfiguration|known_vulnerability",
      "severity": "critical|high|medium|low",
      "cwe_id": "CWE-XXX",
      "owasp_category": "OWASP A1-A10",
      "line_number": <number>,
      "title": "Vulnerability name",
      "description": "What's vulnerable and why it's dangerous",
      "evidence": "Vulnerable code snippet",
      "exploit_scenario": "How this could be exploited",
      "recommendation": "How to fix",
      "secure_code_example": "Fixed code"
    }
  ],
  "security_score": <0-100>,
  "risk_level": "critical|high|medium|low"
}
```
""")

    REFACTORING = Template("""# Code Refactoring Task

## Context
Repository: ${repo_name}
File: ${file_path}
Language: ${language}
Current Metrics: ${complexity_metrics}

## Retrieved Context (from RAG)
${rag_context}

## Code to Refactor
```${language}
${code}
```

## Instructions
Refactor the code to improve:

1. **Readability**
   - Clear variable/function names
   - Reduced complexity
   - Better structure

2. **Maintainability**
   - Single Responsibility Principle
   - DRY (Don't Repeat Yourself)
   - Proper abstraction

3. **Testability**
   - Decoupled logic
   - Dependency injection
   - Pure functions where possible

4. **Design Patterns**
   - Apply appropriate patterns
   - Remove anti-patterns

## Output Format
```json
{
  "refactoring_steps": [
    {
      "step": 1,
      "type": "extract_method|rename|simplify|apply_pattern",
      "description": "What you're refactoring",
      "reasoning": "Why this improves the code",
      "before": "Original code",
      "after": "Refactored code"
    }
  ],
  "full_refactored_code": "Complete refactored version",
  "improvements": {
    "complexity_reduction": "30%",
    "readability_score": "+25%",
    "testability": "improved"
  },
  "explanation": "Overall explanation of changes"
}
```
""")

    CODE_EXPLANATION = Template("""# Code Explanation Task

## Context
File: ${file_path}
Language: ${language}

## Retrieved Context (from RAG)
${rag_context}

## Code to Explain
```${language}
${code}
```

## Instructions
Provide a comprehensive explanation of this code as if explaining to:
- A junior developer (high-level overview)
- A mid-level developer (detailed walkthrough)
- A senior developer (architecture and design decisions)

Include:
1. **High-level purpose** - What does this code do?
2. **Step-by-step walkthrough** - How does it work?
3. **Key algorithms/patterns** - What techniques are used?
4. **Dependencies** - What does it rely on?
5. **Edge cases** - What scenarios does it handle?
6. **Potential improvements** - What could be better?

## Output Format
```json
{
  "summary": "One-sentence description",
  "purpose": "Detailed purpose explanation",
  "walkthrough": [
    {
      "line_range": "1-10",
      "explanation": "What this section does"
    }
  ],
  "key_concepts": ["algorithm X", "pattern Y"],
  "dependencies": ["library A", "module B"],
  "complexity_analysis": "Time and space complexity",
  "edge_cases": ["case 1", "case 2"],
  "suggestions": ["improvement 1", "improvement 2"]
}
```
""")

    DIFF_REVIEW = Template("""# Diff/PR Review Task

## Context
Repository: ${repo_name}
PR/Commit: ${commit_info}
Files Changed: ${files_changed}

## Retrieved Context (from RAG)
${rag_context}

## Diff to Review
```diff
${diff_content}
```

## Instructions
Review this diff/PR focusing on:

1. **Change Impact**
   - What's the purpose of these changes?
   - Are they aligned with the stated goal?

2. **Code Quality**
   - Do changes maintain code quality?
   - Any new issues introduced?

3. **Testing**
   - Are changes testable?
   - Do tests cover new code?

4. **Breaking Changes**
   - Any backward incompatibility?
   - API changes documented?

5. **Best Practices**
   - Follow project conventions?
   - Proper error handling?

## Output Format
```json
{
  "approval_status": "approve|request_changes|comment",
  "summary": "Overall assessment of the changes",
  "strengths": ["positive aspect 1", "positive aspect 2"],
  "concerns": [
    {
      "severity": "blocking|non-blocking",
      "file": "file path",
      "line": <number>,
      "description": "What's the concern",
      "suggestion": "How to address"
    }
  ],
  "questions": ["question 1", "question 2"],
  "suggestions": ["suggestion 1", "suggestion 2"]
}
```
""")

    @classmethod
    def get_prompt(cls, template_name: str, **kwargs) -> str:
        """
        Get a formatted prompt from a template

        Args:
            template_name: Name of the template (e.g., 'GENERAL_REVIEW')
            **kwargs: Variables to substitute in the template

        Returns:
            Formatted prompt string
        """
        template = getattr(cls, template_name, None)
        if template is None:
            raise ValueError(f"Template '{template_name}' not found")

        # Provide defaults for optional parameters
        defaults = {
            'repo_name': 'Unknown',
            'file_path': 'Unknown',
            'language': 'python',
            'rag_context': 'No additional context available',
            'complexity_metrics': 'Not calculated',
            'commit_info': 'N/A',
            'files_changed': 'N/A'
        }

        # Merge defaults with provided kwargs
        params = {**defaults, **kwargs}

        return template.safe_substitute(**params)

    @classmethod
    def get_system_prompt(cls) -> str:
        """Get the system prompt for the LLM"""
        return cls.SYSTEM_PROMPT


# Example usage:
if __name__ == "__main__":
    # Example: Generate a general review prompt
    code_sample = """
def calculate_sum(numbers):
    total = 0
    for i in range(len(numbers)):
        total = total + numbers[i]
    return total
"""

    prompt = PromptTemplates.get_prompt(
        'GENERAL_REVIEW',
        repo_name='example-repo',
        file_path='utils/math.py',
        language='python',
        code=code_sample,
        rag_context='This is a utility module for mathematical operations.'
    )

    print("="*80)
    print("GENERATED PROMPT:")
    print("="*80)
    print(prompt)
