"""
Local RAG (Retrieval-Augmented Generation) with ChromaDB.

Provides document indexing and semantic search using local embeddings.
"""

import sys
from pathlib import Path
from typing import List, Dict, Any
import hashlib

import config

# Lazy imports to avoid loading heavy dependencies unless needed
_chroma_client = None
_embedding_function = None


def _get_chroma_client():
    """Lazy-load ChromaDB client."""
    global _chroma_client
    if _chroma_client is None:
        try:
            import chromadb
            from chromadb.config import Settings
        except ImportError:
            raise ValueError(
                "chromadb not installed. Run: uv add chromadb"
            )

        # Create storage directory
        Path(config.RAG_STORE_DIR).mkdir(parents=True, exist_ok=True)

        # Initialize client
        _chroma_client = chromadb.PersistentClient(
            path=config.RAG_STORE_DIR,
            settings=Settings(anonymized_telemetry=False)
        )

    return _chroma_client


def _get_embedding_function():
    """Lazy-load sentence-transformers embedding function."""
    global _embedding_function
    if _embedding_function is None:
        try:
            from chromadb.utils import embedding_functions
        except ImportError:
            raise ValueError(
                "chromadb not installed. Run: uv add chromadb"
            )

        try:
            # Note: First run will download the model (~80MB for MiniLM)
            print(
                f"Loading embedding model: {config.EMBED_MODEL}...",
                file=sys.stderr
            )
            _embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name=config.EMBED_MODEL
            )
        except Exception as e:
            raise ValueError(f"Failed to load embedding model: {str(e)}")

    return _embedding_function


def _chunk_text(text: str, chunk_size: int = config.RAG_CHUNK_SIZE) -> List[str]:
    """Split text into overlapping chunks."""
    words = text.split()
    chunks = []

    overlap = config.RAG_CHUNK_OVERLAP

    for i in range(0, len(words), chunk_size - overlap):
        chunk = ' '.join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)

    return chunks


def rag_index(path: str) -> str:
    """
    Index a document into the RAG vector store.

    Args:
        path: Path to text file to index

    Returns:
        Success message with chunk count

    Raises:
        ValueError: If file is invalid or too large
        FileNotFoundError: If file does not exist
    """
    file_path = Path(path).resolve()

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if not file_path.is_file():
        raise ValueError(f"Not a file: {path}")

    # Check size
    size = file_path.stat().st_size
    if size > config.MAX_FILE_SIZE:
        raise ValueError(
            f"File too large: {size} bytes (max {config.MAX_FILE_SIZE})"
        )

    # Read content
    try:
        content = file_path.read_text(encoding='utf-8', errors='ignore')
    except PermissionError:
        raise ValueError(f"Permission denied: {path}")

    if not content.strip():
        raise ValueError("File is empty")

    # Chunk text
    chunks = _chunk_text(content)

    if not chunks:
        raise ValueError("No chunks generated from file")

    # Get ChromaDB collection
    client = _get_chroma_client()
    embedding_fn = _get_embedding_function()

    collection = client.get_or_create_collection(
        name="documents",
        embedding_function=embedding_fn,
        metadata={"description": "Document collection for RAG"}
    )

    # Generate document ID
    doc_id = hashlib.md5(str(file_path).encode()).hexdigest()[:16]

    # Prepare data for insertion
    ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [
        {
            "path": str(file_path),
            "chunk_index": i,
            "total_chunks": len(chunks)
        }
        for i in range(len(chunks))
    ]

    # Index chunks
    collection.upsert(
        ids=ids,
        documents=chunks,
        metadatas=metadatas
    )

    return f"Indexed {len(chunks)} chunks from {file_path.name}"


def rag_search(query: str, k: int = 5) -> List[Dict[str, Any]]:
    """
    Search the RAG vector store.

    Args:
        query: Search query
        k: Number of results to return

    Returns:
        List of dicts with keys: path, score, snippet

    Raises:
        ValueError: If query is invalid or store is empty
    """
    if not query.strip():
        raise ValueError("Query cannot be empty")

    # Get ChromaDB collection
    client = _get_chroma_client()
    embedding_fn = _get_embedding_function()

    try:
        collection = client.get_collection(
            name="documents",
            embedding_function=embedding_fn
        )
    except Exception:
        raise ValueError(
            "No documents indexed yet. Use rag_index to add documents first."
        )

    # Query
    results = collection.query(
        query_texts=[query],
        n_results=k
    )

    # Format results
    formatted = []
    if results['documents'] and results['documents'][0]:
        for i, doc in enumerate(results['documents'][0]):
            metadata = results['metadatas'][0][i]
            distance = results['distances'][0][i]

            # Convert distance to similarity score (0-1)
            # ChromaDB uses L2 distance by default
            score = 1.0 / (1.0 + distance)

            formatted.append({
                "path": metadata['path'],
                "score": round(score, 3),
                "snippet": doc[:200] + "..." if len(doc) > 200 else doc
            })

    return formatted
