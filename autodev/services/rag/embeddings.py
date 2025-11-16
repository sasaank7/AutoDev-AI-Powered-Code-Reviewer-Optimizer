"""
Embedding Service
Generates embeddings for code and text
"""

import logging
from typing import List, Optional
import os

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Service for generating embeddings
    Supports OpenAI and HuggingFace models
    """

    def __init__(
        self,
        provider: str = "openai",
        model_name: Optional[str] = None
    ):
        """
        Initialize embedding service

        Args:
            provider: 'openai' or 'huggingface'
            model_name: Optional model name (defaults based on provider)
        """
        self.provider = provider.lower()

        if self.provider == "openai":
            self.model_name = model_name or "text-embedding-3-large"
            self._init_openai()
        elif self.provider == "huggingface":
            self.model_name = model_name or "BAAI/bge-large-en-v1.5"
            self._init_huggingface()
        else:
            raise ValueError(f"Unsupported provider: {provider}")

        logger.info(f"Initialized {provider} embedding service with model: {self.model_name}")

    def _init_openai(self):
        """Initialize OpenAI embeddings"""
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("OpenAI package not installed. Run: pip install openai")

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set")

        self.client = OpenAI(api_key=api_key)

    def _init_huggingface(self):
        """Initialize HuggingFace embeddings"""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            raise ImportError(
                "sentence-transformers not installed. Run: pip install sentence-transformers"
            )

        self.model = SentenceTransformer(self.model_name)

    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        return self.embed_batch([text])[0]

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        if self.provider == "openai":
            return self._embed_openai(texts)
        elif self.provider == "huggingface":
            return self._embed_huggingface(texts)

    def _embed_openai(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using OpenAI"""
        try:
            response = self.client.embeddings.create(
                model=self.model_name,
                input=texts
            )

            embeddings = [item.embedding for item in response.data]
            return embeddings

        except Exception as e:
            logger.error(f"Error generating OpenAI embeddings: {e}", exc_info=True)
            raise

    def _embed_huggingface(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using HuggingFace"""
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True)
            return embeddings.tolist()

        except Exception as e:
            logger.error(f"Error generating HuggingFace embeddings: {e}", exc_info=True)
            raise

    def get_embedding_dim(self) -> int:
        """Get the dimension of embeddings"""
        if self.provider == "openai":
            # OpenAI embedding dimensions
            dims = {
                "text-embedding-3-small": 1536,
                "text-embedding-3-large": 3072,
                "text-embedding-ada-002": 1536
            }
            return dims.get(self.model_name, 1536)

        elif self.provider == "huggingface":
            # Get from model
            return self.model.get_sentence_embedding_dimension()


class CodeChunker:
    """
    Chunks code into meaningful segments for embedding
    """

    @staticmethod
    def chunk_by_function(code: str, language: str = "python") -> List[Dict[str, str]]:
        """
        Chunk code by functions/methods

        Args:
            code: Source code
            language: Programming language

        Returns:
            List of chunks with metadata
        """
        if language.lower() == "python":
            return CodeChunker._chunk_python_functions(code)
        else:
            # Fallback to line-based chunking
            return CodeChunker.chunk_by_lines(code)

    @staticmethod
    def _chunk_python_functions(code: str) -> List[Dict[str, str]]:
        """Chunk Python code by functions"""
        import ast

        try:
            tree = ast.parse(code)
            chunks = []

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    # Extract function code
                    lines = code.split('\n')
                    start = node.lineno - 1
                    end = node.end_lineno if hasattr(node, 'end_lineno') else start + 1

                    func_code = '\n'.join(lines[start:end])

                    chunks.append({
                        "text": func_code,
                        "type": "function",
                        "name": node.name,
                        "line_start": node.lineno,
                        "line_end": end
                    })

            # If no functions found, return whole code
            if not chunks:
                chunks = [{"text": code, "type": "module"}]

            return chunks

        except SyntaxError:
            # If parsing fails, fallback to line-based chunking
            return CodeChunker.chunk_by_lines(code)

    @staticmethod
    def chunk_by_lines(
        code: str,
        chunk_size: int = 50,
        overlap: int = 10
    ) -> List[Dict[str, str]]:
        """
        Chunk code by lines with overlap

        Args:
            code: Source code
            chunk_size: Number of lines per chunk
            overlap: Number of overlapping lines

        Returns:
            List of chunks
        """
        lines = code.split('\n')
        chunks = []

        for i in range(0, len(lines), chunk_size - overlap):
            chunk_lines = lines[i:i + chunk_size]
            chunk_text = '\n'.join(chunk_lines)

            chunks.append({
                "text": chunk_text,
                "type": "lines",
                "line_start": i + 1,
                "line_end": min(i + chunk_size, len(lines))
            })

        return chunks


# Example usage
if __name__ == "__main__":
    # Test embedding service
    service = EmbeddingService(provider="huggingface")

    texts = [
        "def hello(): print('Hello')",
        "class MyClass: pass"
    ]

    embeddings = service.embed_batch(texts)
    print(f"Generated {len(embeddings)} embeddings")
    print(f"Embedding dimension: {len(embeddings[0])}")

    # Test chunker
    code = """
def add(a, b):
    return a + b

def multiply(a, b):
    return a * b
"""

    chunks = CodeChunker.chunk_by_function(code, "python")
    print(f"\nChunked into {len(chunks)} segments")
    for chunk in chunks:
        print(f"  - {chunk['type']}: {chunk.get('name', 'N/A')}")
