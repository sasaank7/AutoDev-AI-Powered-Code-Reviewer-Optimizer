"""
AutoDev - AI-Powered Code Reviewer & Optimizer
"""

__version__ = "1.0.0"
__author__ = "AutoDev Contributors"
__description__ = "AI-powered code analysis, optimization, and refactoring tool"

from .services.llm.orchestrator import AnalysisOrchestrator
from .services.analysis.code_analyzer import CodeAnalyzer
from .services.rag.rag_service import RAGService

__all__ = [
    "AnalysisOrchestrator",
    "CodeAnalyzer",
    "RAGService",
]
