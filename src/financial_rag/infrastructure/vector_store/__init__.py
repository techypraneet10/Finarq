"""Vector store infrastructure package."""

from financial_rag.config.settings import QdrantSettings, get_settings
from financial_rag.domain.interfaces.vector_store import VectorStoreProtocol
from financial_rag.infrastructure.vector_store.qdrant import QdrantVectorStoreAdapter

_vector_store_instances: dict[str, VectorStoreProtocol] = {}


def get_vector_store(
    qdrant_settings: QdrantSettings | None = None,
) -> VectorStoreProtocol:
    """Factory function returning configured vector store adapter."""
    settings = qdrant_settings or get_settings().qdrant
    cache_key = f"{settings.location}:{settings.host}:{settings.port}:{settings.collection_name}"
    if cache_key not in _vector_store_instances:
        _vector_store_instances[cache_key] = QdrantVectorStoreAdapter(qdrant_settings=settings)
    return _vector_store_instances[cache_key]


__all__ = [
    "QdrantVectorStoreAdapter",
    "VectorStoreProtocol",
    "get_vector_store",
]
