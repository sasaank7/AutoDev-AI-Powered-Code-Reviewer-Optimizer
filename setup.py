"""
Setup script for AutoDev
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="autodev",
    version="1.0.0",
    description="AI-Powered Code Reviewer & Optimizer",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Your Name",
    author_email="your.email@example.com",
    url="https://github.com/yourusername/AutoDev-AI-Powered-Code-Reviewer-Optimizer",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "fastapi>=0.104.1",
        "uvicorn[standard]>=0.24.0",
        "openai>=1.3.0",
        "anthropic>=0.7.0",
        "langchain>=0.1.0",
        "faiss-cpu>=1.7.4",
        "streamlit>=1.28.0",
        "pydantic>=2.5.0",
        "python-dotenv>=1.0.0",
        "requests>=2.31.0",
        "aiohttp>=3.9.1",
        "sentence-transformers>=2.2.2",
        "radon>=6.0.1",
        "PyGithub>=2.1.1",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-asyncio>=0.21.1",
            "pytest-cov>=4.1.0",
            "black>=23.11.0",
            "isort>=5.12.0",
            "mypy>=1.7.0",
            "flake8>=6.1.0",
            "pylint>=3.0.3",
        ],
        "chroma": [
            "chromadb>=0.4.18",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Quality Assurance",
        "Topic :: Software Development :: Testing",
    ],
    keywords="ai code-review llm rag optimization refactoring",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/AutoDev-AI-Powered-Code-Reviewer-Optimizer/issues",
        "Source": "https://github.com/yourusername/AutoDev-AI-Powered-Code-Reviewer-Optimizer",
    },
)
