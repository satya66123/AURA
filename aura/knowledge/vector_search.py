
from dataclasses import dataclass
from typing import Any

from aura.knowledge.embedding_generator import EmbeddingGenerator
from aura.knowledge.vector_store import VectorStore


@dataclass(frozen=True)
class SearchResult:
    """A document chunk returned by vector similarity search."""

    chunk_id: str
    text: str
    metadata: dict[str, Any]
    distance: float
    similarity: float


class VectorSearch:
    """Search stored document chunks using vector similarity."""

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_generator: EmbeddingGenerator
    ):
        if vector_store is None:
            raise ValueError("Vector store must not be None")

        if embedding_generator is None:
            raise ValueError("Embedding generator must not be None")

        self.vector_store = vector_store
        self.embedding_generator = embedding_generator

    def search(
        self,
        query: str,
        top_k: int = 5
    ) -> list[SearchResult]:
        """Return the most similar stored chunks for a query."""

        if not isinstance(query, str):
            raise TypeError("Query must be a string")

        if not query.strip():
            raise ValueError("Query must not be empty")

        if not isinstance(top_k, int) or isinstance(top_k, bool):
            raise TypeError("top_k must be an integer")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        collection = self.vector_store.collection
        total_chunks = collection.count()

        if total_chunks == 0:
            return []

        query_embedding = self.embedding_generator.generate_embedding(
            query
        )

        if not isinstance(query_embedding, list) or not query_embedding:
            raise ValueError("Query embedding must not be empty")

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, total_chunks),
            include=["documents", "metadatas", "distances"]
        )

        ids = results.get("ids", [[]])[0]
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        if not (
            len(ids) == len(documents)
            == len(metadatas) == len(distances)
        ):
            raise ValueError("Invalid vector search response")

        search_results = []

        for chunk_id, document, metadata, distance in zip(
            ids, documents, metadatas, distances
        ):
            if not isinstance(document, str):
                raise ValueError("Search result contains invalid text")

            if not isinstance(metadata, dict):
                raise ValueError("Search result contains invalid metadata")

            if isinstance(distance, bool) or not isinstance(
                distance, (int, float)
            ):
                raise ValueError("Search result contains invalid distance")

            search_results.append(
                SearchResult(
                    chunk_id=chunk_id,
                    text=document,
                    metadata=metadata,
                    distance=float(distance),
                    similarity=1.0 - float(distance)
                )
            )

        return search_results
