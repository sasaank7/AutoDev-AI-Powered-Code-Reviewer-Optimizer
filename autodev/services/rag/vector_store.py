"""
Vector Store Implementation
Uses FAISS or ChromaDB for semantic search
"""

import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import pickle

logger = logging.getLogger(__name__)


class VectorStore:
    """
    Vector store for semantic code search
    Supports FAISS and ChromaDB
    """

    def __init__(
        self,
        store_type: str = "faiss",
        persist_path: Optional[str] = None,
        embedding_dim: int = 1536
    ):
        """
        Initialize vector store

        Args:
            store_type: Type of vector store ('faiss' or 'chroma')
            persist_path: Path to persist the vector store
            embedding_dim: Dimension of embeddings
        """
        self.store_type = store_type.lower()
        self.persist_path = persist_path
        self.embedding_dim = embedding_dim

        if self.store_type == "faiss":
            self.store = self._init_faiss()
        elif self.store_type == "chroma":
            self.store = self._init_chroma()
        else:
            raise ValueError(f"Unsupported store type: {store_type}")

        self.documents = []  # Store document metadata
        logger.info(f"Initialized {store_type} vector store")

    def _init_faiss(self):
        """Initialize FAISS index"""
        try:
            import faiss
        except ImportError:
            raise ImportError("FAISS not installed. Run: pip install faiss-cpu")

        # Use IndexFlatL2 for simplicity (can be upgraded to IndexIVFFlat for large datasets)
        index = faiss.IndexFlatL2(self.embedding_dim)
        return index

    def _init_chroma(self):
        """Initialize ChromaDB"""
        try:
            import chromadb
        except ImportError:
            raise ImportError("ChromaDB not installed. Run: pip install chromadb")

        client = chromadb.Client()
        collection = client.create_collection(name="autodev_code")
        return collection

    def add_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadata: Optional[List[Dict[str, Any]]] = None
    ):
        """
        Add documents to the vector store

        Args:
            documents: List of text documents
            embeddings: List of embedding vectors
            metadata: Optional metadata for each document
        """
        if self.store_type == "faiss":
            self._add_to_faiss(documents, embeddings, metadata)
        elif self.store_type == "chroma":
            self._add_to_chroma(documents, embeddings, metadata)

        logger.info(f"Added {len(documents)} documents to vector store")

    def _add_to_faiss(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadata: Optional[List[Dict[str, Any]]]
    ):
        """Add documents to FAISS index"""
        import numpy as np

        # Convert embeddings to numpy array
        embeddings_array = np.array(embeddings).astype('float32')

        # Add to index
        self.store.add(embeddings_array)

        # Store document metadata
        for i, doc in enumerate(documents):
            self.documents.append({
                "text": doc,
                "metadata": metadata[i] if metadata else {}
            })

    def _add_to_chroma(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadata: Optional[List[Dict[str, Any]]]
    ):
        """Add documents to ChromaDB"""
        ids = [f"doc_{i}" for i in range(len(self.documents), len(self.documents) + len(documents))]

        self.store.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadata if metadata else [{}] * len(documents),
            ids=ids
        )

        # Update document count
        self.documents.extend([{"text": doc, "metadata": meta} for doc, meta in zip(documents, metadata or [{}] * len(documents))])

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents

        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return

        Returns:
            List of similar documents with scores
        """
        if self.store_type == "faiss":
            return self._search_faiss(query_embedding, top_k)
        elif self.store_type == "chroma":
            return self._search_chroma(query_embedding, top_k)

    def _search_faiss(
        self,
        query_embedding: List[float],
        top_k: int
    ) -> List[Dict[str, Any]]:
        """Search FAISS index"""
        import numpy as np

        # Convert to numpy array
        query_array = np.array([query_embedding]).astype('float32')

        # Search
        distances, indices = self.store.search(query_array, top_k)

        # Format results
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.documents):
                results.append({
                    "text": self.documents[idx]["text"],
                    "metadata": self.documents[idx]["metadata"],
                    "score": float(distances[0][i])
                })

        return results

    def _search_chroma(
        self,
        query_embedding: List[float],
        top_k: int
    ) -> List[Dict[str, Any]]:
        """Search ChromaDB"""
        results = self.store.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        # Format results
        formatted_results = []
        for i in range(len(results['documents'][0])):
            formatted_results.append({
                "text": results['documents'][0][i],
                "metadata": results['metadatas'][0][i],
                "score": results['distances'][0][i] if 'distances' in results else 0.0
            })

        return formatted_results

    def save(self):
        """Persist the vector store to disk"""
        if not self.persist_path:
            logger.warning("No persist path specified, skipping save")
            return

        persist_dir = Path(self.persist_path)
        persist_dir.mkdir(parents=True, exist_ok=True)

        if self.store_type == "faiss":
            import faiss
            # Save FAISS index
            faiss.write_index(self.store, str(persist_dir / "index.faiss"))

            # Save documents
            with open(persist_dir / "documents.pkl", "wb") as f:
                pickle.dump(self.documents, f)

            logger.info(f"Saved FAISS index to {persist_dir}")

        elif self.store_type == "chroma":
            # ChromaDB persists automatically if configured
            logger.info("ChromaDB persistence handled automatically")

    def load(self):
        """Load the vector store from disk"""
        if not self.persist_path:
            logger.warning("No persist path specified, skipping load")
            return

        persist_dir = Path(self.persist_path)

        if not persist_dir.exists():
            logger.warning(f"Persist directory {persist_dir} does not exist")
            return

        if self.store_type == "faiss":
            import faiss
            # Load FAISS index
            index_path = persist_dir / "index.faiss"
            if index_path.exists():
                self.store = faiss.read_index(str(index_path))

            # Load documents
            docs_path = persist_dir / "documents.pkl"
            if docs_path.exists():
                with open(docs_path, "rb") as f:
                    self.documents = pickle.load(f)

            logger.info(f"Loaded FAISS index from {persist_dir}")

    def clear(self):
        """Clear the vector store"""
        if self.store_type == "faiss":
            self.store.reset()
        elif self.store_type == "chroma":
            # ChromaDB doesn't have a simple reset, so recreate the collection
            import chromadb
            client = chromadb.Client()
            client.delete_collection("autodev_code")
            self.store = client.create_collection(name="autodev_code")

        self.documents = []
        logger.info("Cleared vector store")


# Example usage
if __name__ == "__main__":
    import numpy as np

    # Create a vector store
    store = VectorStore(store_type="faiss", embedding_dim=384)

    # Sample documents and embeddings
    documents = [
        "def hello(): print('Hello, world!')",
        "class Calculator: pass",
        "import numpy as np"
    ]

    # Random embeddings for testing
    embeddings = [np.random.rand(384).tolist() for _ in range(3)]

    metadata = [
        {"file": "hello.py", "line": 1},
        {"file": "calc.py", "line": 5},
        {"file": "math_utils.py", "line": 1}
    ]

    # Add documents
    store.add_documents(documents, embeddings, metadata)

    # Search
    query_embedding = np.random.rand(384).tolist()
    results = store.search(query_embedding, top_k=2)

    print("Search Results:")
    for result in results:
        print(f"  - {result['text']} (score: {result['score']:.4f})")
