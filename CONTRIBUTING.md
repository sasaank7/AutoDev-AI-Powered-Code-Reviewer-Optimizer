# Contributing to AutoDev

Thank you for your interest in contributing to AutoDev! This document provides guidelines and instructions for contributing.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and collaborative environment.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/yourusername/AutoDev-AI-Powered-Code-Reviewer-Optimizer/issues)
2. If not, create a new issue with:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)
   - Relevant logs or screenshots

### Suggesting Features

1. Check existing [Issues](https://github.com/yourusername/AutoDev-AI-Powered-Code-Reviewer-Optimizer/issues) and [Discussions](https://github.com/yourusername/AutoDev-AI-Powered-Code-Reviewer-Optimizer/discussions)
2. Create a new issue with:
   - Clear description of the feature
   - Use cases and benefits
   - Potential implementation approach
   - Any alternatives considered

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/AutoDev-AI-Powered-Code-Reviewer-Optimizer.git
   cd AutoDev-AI-Powered-Code-Reviewer-Optimizer
   ```

2. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Set up development environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   pip install -e .[dev]  # Install dev dependencies
   ```

4. **Make your changes**
   - Write clean, documented code
   - Follow the existing code style
   - Add tests for new features
   - Update documentation as needed

5. **Run tests**
   ```bash
   # Format code
   black autodev/
   isort autodev/

   # Lint
   flake8 autodev/
   pylint autodev/

   # Type check
   mypy autodev/

   # Run tests
   pytest tests/
   ```

6. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add amazing feature"
   ```

   Use conventional commit messages:
   - `feat:` New feature
   - `fix:` Bug fix
   - `docs:` Documentation changes
   - `style:` Code style changes (formatting, etc.)
   - `refactor:` Code refactoring
   - `test:` Test additions or changes
   - `chore:` Maintenance tasks

7. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

   Then create a Pull Request on GitHub with:
   - Clear description of changes
   - Reference to related issues
   - Screenshots/examples if applicable

## Development Guidelines

### Code Style

- Follow PEP 8 for Python code
- Use type hints wherever possible
- Write docstrings for all public functions/classes
- Keep functions small and focused
- Maximum line length: 100 characters

### Testing

- Write unit tests for new features
- Maintain test coverage above 80%
- Use pytest for testing
- Mock external dependencies (LLM APIs, etc.)

### Documentation

- Update README.md for user-facing changes
- Update ARCHITECTURE.md for architectural changes
- Add docstrings to new functions/classes
- Include examples in documentation

### Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>(<scope>): <subject>

<body>

<footer>
```

Example:
```
feat(rag): add support for ChromaDB vector store

- Implement ChromaDB adapter
- Add configuration options
- Update documentation

Closes #123
```

## Project Structure

```
autodev/
├── backend/       # FastAPI backend
├── frontend/      # Streamlit UI
├── services/      # Core services (LLM, RAG, Analysis)
├── prompts/       # Prompt templates
├── evaluations/   # Benchmarking and metrics
└── utils/         # Utility functions
```

## Areas for Contribution

### High Priority

- [ ] Support for more programming languages
- [ ] Improved error handling and logging
- [ ] Performance optimizations
- [ ] More comprehensive test coverage

### Medium Priority

- [ ] GitHub PR integration
- [ ] CI/CD pipeline improvements
- [ ] VSCode extension
- [ ] Custom rule engine

### Good First Issues

Look for issues tagged with `good-first-issue` in the GitHub issue tracker.

## Getting Help

- Join our [Discussions](https://github.com/yourusername/AutoDev-AI-Powered-Code-Reviewer-Optimizer/discussions)
- Check the [Documentation](README.md)
- Ask questions in issues

## Recognition

Contributors will be:
- Listed in README.md
- Mentioned in release notes
- Credited in relevant documentation

Thank you for contributing to AutoDev! 🎉
