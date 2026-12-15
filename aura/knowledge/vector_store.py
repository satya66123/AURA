
from pathlib import Path
from typing import Any
import math

import chromadb

from aura.knowledge.document_chunker import DocumentChunk


class VectorStore:
    """Persist document chunk embeddings using ChromaDB."""

    DEFAULT_COLLECTION = "aura_knowledge"

    def __init__(
        self,
        persist_directory: Path,
        collection_name: str = DEFAULT_COLLECTION
    ):
        if not collection_name or not collection_name.strip():
            raise ValueError("Collection name must not be empty")

        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory)
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    @staticmethod
    def _validate_metadata(metadata: dict[str, Any]) -> dict:
        """Validate metadata values supported by ChromaDB."""

        if not isinstance(metadata, dict):
            raise TypeError("Document metadata must be a dictionary")

        result = {}

        for key, value in metadata.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError("Metadata keys must be non-empty strings")

            if value is None:
                continue

            if isinstance(value, (str, int, float, bool)):
                if isinstance(value, float) and not math.isfinite(value):
                    raise ValueError("Metadata values must be finite")
                result[key] = value
            else:
                raise TypeError(
                    f"Unsupported metadata value for '{key}'"
                )

        return result

    @staticmethod
    def _validate_embedding(embedding: list[float]) -> list[float]:
        if not isinstance(embedding, list) or not embedding:
            raise ValueError("Embedding must be a non-empty list")

        if any(
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not math.isfinite(value)
            for value in embedding
        ):
            raise ValueError("Embedding must contain finite numbers")

        return [float(value) for value in embedding]

    def add_chunks(
        self,
        document_id: str,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
        document_metadata: dict[str, Any] | None = None
    ) -> list[str]:
        """Store document chunks and their corresponding embeddings."""

        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("Document ID must not be empty")

        if not isinstance(chunks, list):
            raise TypeError("Chunks must be a list")

        if not isinstance(embeddings, list):
            raise TypeError("Embeddings must be a list")

        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings count must match")

        if not chunks:
            return []

        base_metadata = self._validate_metadata(
            document_metadata or {}
        )

        reserved_keys = {
            "document_id",
            "chunk_index",
            "start_index",
            "end_index"
        }

        if reserved_keys.intersection(base_metadata):
            raise ValueError("Document metadata contains reserved keys")

        ids = []
        documents = []
        metadatas = []
        validated_embeddings = []

        for chunk, embedding in zip(chunks, embeddings):
            if not isinstance(chunk, DocumentChunk):
                raise TypeError("Every item must be a DocumentChunk")

            if not isinstance(chunk.text, str) or not chunk.text.strip():
                raise ValueError("Chunk text must not be empty")

            chunk_id = f"{document_id}_{chunk.chunk_index}"

            ids.append(chunk_id)
            documents.append(chunk.text)

            metadatas.append({
                **base_metadata,
                "document_id": document_id,
                "chunk_index": chunk.chunk_index,
                "start_index": chunk.start_index,
                "end_index": chunk.end_index
            })

            validated_embeddings.append(
                self._validate_embedding(embedding)
            )

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=validated_embeddings,
            metadatas=metadatas
        )

        return ids

    def get_document_chunks(self, document_id: str) -> dict:
        """Retrieve stored chunks belonging to a document."""

        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("Document ID must not be empty")

        return self.collection.get(
            where={"document_id": document_id},
            include=["documents", "metadatas", "embeddings"]
        )

    def delete_document(self, document_id: str) -> bool:
        """Delete all stored vector records for a document."""

        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("Document ID must not be empty")

        existing = self.collection.get(
            where={"document_id": document_id},
            include=[]
        )

        ids = existing.get("ids", [])

        if not ids:
            return False

        self.collection.delete(ids=ids)
        return True

    def count(self) -> int:
        """Return the number of stored chunks."""

        return self.collection.count()
