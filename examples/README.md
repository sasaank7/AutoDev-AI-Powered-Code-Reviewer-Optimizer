# AutoDev Examples

This directory contains examples demonstrating how to use AutoDev.

## Available Examples

### 1. Simple Analysis (`simple_analysis.py`)

Demonstrates basic code analysis using AutoDev's Python API.

**Run:**
```bash
python examples/simple_analysis.py
```

**What it does:**
- Analyzes a code snippet with known issues
- Runs both static and AI-powered analysis
- Displays issues, recommendations, and quality scores
- Compares before/after refactoring metrics

### 2. Using the API (`api_examples.py`)

Coming soon - examples of using the FastAPI endpoints.

### 3. Batch Analysis (`batch_analysis.py`)

Coming soon - analyze multiple files at once.

### 4. Custom Analysis (`custom_analysis.py`)

Coming soon - create custom analysis workflows.

## Prerequisites

Before running examples:

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment:
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

3. Ensure you have an OpenAI API key (or configure another provider)

## Example Output

```
================================================================================
AutoDev - Code Analysis Example
================================================================================

Analyzing code snippet...

Step 1: Running static analysis...
✓ Lines of Code: 15
✓ Functions: 2
✓ Cyclomatic Complexity: 4
✓ Maintainability Index: 68.50

Step 2: Running AI analysis...
✓ Analysis complete!

================================================================================
RESULTS
================================================================================

Found 2 issues:

1. [MEDIUM] Inefficient loop iteration
   Line: 4
   Type: code_smell
   Description: Using range(len()) is not Pythonic
   Recommendation: Use direct iteration over the list

2. [LOW] Redundant variable initialization
   Line: 10
   Type: code_smell
   Description: max_val can be simplified
   Recommendation: Use built-in max() function

Summary:
  Code is functional but has maintainability issues. Consider refactoring loops
  and using built-in functions.

Overall Quality Score: 72/100
  ⚠ Good code, but room for improvement

================================================================================
```

## Next Steps

- Check out the [main README](../README.md) for full documentation
- Explore the [architecture](../autodev/ARCHITECTURE.md)
- Try the [Streamlit UI](../autodev/frontend/app.py)
- Read the [API documentation](http://localhost:8000/docs) (when backend is running)
