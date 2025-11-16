"""
RAG (Retrieval-Augmented Generation) Service
Orchestrates code indexing and retrieval for context-aware analysis
"""

import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

from .vector_store import VectorStore
from .embeddings import EmbeddingService, CodeChunker

logger = logging.getLogger(__name__)


class RAGService:
    """
    RAG service for context-aware code analysis
    Indexes code and retrieves relevant context for LLM prompts
    """

    def __init__(
        self,
        vector_store_type: str = "faiss",
        embedding_provider: str = "openai",
        persist_path: Optional[str] = None
    ):
        """
        Initialize RAG service

        Args:
            vector_store_type: Type of vector store ('faiss' or 'chroma')
            embedding_provider: Embedding provider ('openai' or 'huggingface')
            persist_path: Path to persist the vector store
        """
        # Initialize embedding service
        self.embedding_service = EmbeddingService(provider=embedding_provider)

        # Get embedding dimension
        embedding_dim = self.embedding_service.get_embedding_dim()

        # Initialize vector store
        self.vector_store = VectorStore(
            store_type=vector_store_type,
            persist_path=persist_path,
            embedding_dim=embedding_dim
        )

        self.chunker = CodeChunker()

        logger.info("RAG service initialized")

    def index_code(
        self,
        code: str,
        language: str = "python",
        file_path: Optional[str] = None,
        chunk_strategy: str = "function"
    ):
        """
        Index code into the vector store

        Args:
            code: Source code to index
            language: Programming language
            file_path: Optional file path for metadata
            chunk_strategy: 'function' or 'lines'
        """
        logger.info(f"Indexing code: {file_path or 'snippet'}")

        # Chunk the code
        if chunk_strategy == "function":
            chunks = self.chunker.chunk_by_function(code, language)
        else:
            chunks = self.chunker.chunk_by_lines(code)

        if not chunks:
            logger.warning("No chunks generated from code")
            return

        # Extract texts for embedding
        texts = [chunk["text"] for chunk in chunks]

        # Generate embeddings
        embeddings = self.embedding_service.embed_batch(texts)

        # Prepare metadata
        metadata = []
        for chunk in chunks:
            meta = {
                "file_path": file_path or "unknown",
                "language": language,
                "type": chunk.get("type", "unknown"),
                "line_start": chunk.get("line_start"),
                "line_end": chunk.get("line_end")
            }

            if "name" in chunk:
                meta["name"] = chunk["name"]

            metadata.append(meta)

        # Add to vector store
        self.vector_store.add_documents(texts, embeddings, metadata)

        logger.info(f"Indexed {len(chunks)} chunks")

    def index_repository(
        self,
        repo_path: str,
        file_extensions: Optional[List[str]] = None
    ):
        """
        Index an entire repository

        Args:
            repo_path: Path to the repository
            file_extensions: List of file extensions to index (e.g., ['.py', '.js'])
        """
        repo_path = Path(repo_path)

        if not repo_path.exists():
            raise ValueError(f"Repository path does not exist: {repo_path}")

        # Default extensions
        if file_extensions is None:
            file_extensions = ['.py', '.js', '.ts', '.java', '.cpp', '.go', '.rs']

        # Find all code files
        code_files = []
        for ext in file_extensions:
            code_files.extend(repo_path.rglob(f"*{ext}"))

        logger.info(f"Found {len(code_files)} code files to index")

        # Index each file
        for file_path in code_files:
            try:
                # Detect language from extension
                language = self._detect_language(file_path.suffix)

                # Read file
                with open(file_path, 'r', encoding='utf-8') as f:
                    code = f.read()

                # Index code
                self.index_code(
                    code=code,
                    language=language,
                    file_path=str(file_path)
                )

            except Exception as e:
                logger.error(f"Error indexing {file_path}: {e}")
                continue

        logger.info(f"Repository indexing complete")

    def retrieve_context(
        self,
        query: str,
        top_k: int = 5
    ) -> str:
        """
        Retrieve relevant context for a query

        Args:
            query: Query text (e.g., code snippet or description)
            top_k: Number of results to retrieve

        Returns:
            Formatted context string
        """
        # Generate query embedding
        query_embedding = self.embedding_service.embed_text(query)

        # Search vector store
        results = self.vector_store.search(query_embedding, top_k)

        # Format context
        context_parts = []
        context_parts.append(f"Retrieved {len(results)} relevant code segments:\n")

        for i, result in enumerate(results, 1):
            meta = result["metadata"]
            text = result["text"]
            score = result["score"]

            context_parts.append(f"\n--- Segment {i} ---")
            context_parts.append(f"File: {meta.get('file_path', 'unknown')}")

            if "name" in meta:
                context_parts.append(f"Function: {meta['name']}")

            if "line_start" in meta:
                context_parts.append(f"Lines: {meta['line_start']}-{meta.get('line_end', '?')}")

            context_parts.append(f"Relevance Score: {score:.4f}")
            context_parts.append(f"\n```{meta.get('language', 'code')}")
            context_parts.append(text)
            context_parts.append("```\n")

        return "\n".join(context_parts)

    def _detect_language(self, extension: str) -> str:
        """Detect programming language from file extension"""
        language_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c',
            '.go': 'go',
            '.rs': 'rust',
            '.rb': 'ruby',
            '.php': 'php'
        }

        return language_map.get(extension.lower(), 'unknown')

    def save(self):
        """Persist the vector store"""
        self.vector_store.save()

    def load(self):
        """Load the vector store"""
        self.vector_store.load()

    def clear(self):
        """Clear the vector store"""
        self.vector_store.clear()


# Example usage
if __name__ == "__main__":
    # Initialize RAG service
    rag = RAGService(
        vector_store_type="faiss",
        embedding_provider="huggingface",
        persist_path="./data/vector_store"
    )

    # Index some code
    sample_code = """
def calculate_sum(numbers):
    '''Calculate sum of numbers'''
    total = 0
    for num in numbers:
        total += num
    return total

def calculate_average(numbers):
    '''Calculate average of numbers'''
    if not numbers:
        return 0
    return calculate_sum(numbers) / len(numbers)
"""

    rag.index_code(sample_code, "python", "math_utils.py")

    # Retrieve context
    query = "How to calculate the sum of numbers?"
    context = rag.retrieve_context(query, top_k=3)

    print("Retrieved Context:")
    print(context)

    # Save the index
    rag.save()
