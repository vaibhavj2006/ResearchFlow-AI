"""
Local vector store using ChromaDB + sentence-transformers.
Free alternative to Azure AI Search.
Stores all past research sessions so the agent has memory.
"""
import os
import chromadb
from chromadb.utils import embedding_functions
from typing import List


CHROMA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "chroma_db")


def _get_client() -> chromadb.ClientAPI:
    os.makedirs(CHROMA_PATH, exist_ok=True)
    return chromadb.PersistentClient(path=CHROMA_PATH)


def _get_collection(name: str = "research_sessions"):
    client = _get_client()
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"   # small, fast, free
    )
    return client.get_or_create_collection(name=name, embedding_function=ef)


def store_research(session_id: str, task: str, content: str) -> None:
    """Persist a research chunk to the vector store."""
    collection = _get_collection()
    collection.upsert(
        documents=[content],
        metadatas=[{"session_id": session_id, "task": task}],
        ids=[f"{session_id}_{hash(content) & 0xFFFF}"],
    )


def search_past_research(query: str, n_results: int = 5) -> List[str]:
    """Semantic search over all past sessions (task memory)."""
    collection = _get_collection()
    try:
        results = collection.query(query_texts=[query], n_results=n_results)
        return results["documents"][0] if results["documents"] else []
    except Exception:
        return []
