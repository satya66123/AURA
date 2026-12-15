
from typing import Any

from aura.knowledge.vector_store import VectorStore


class MetadataFilter:
    """Retrieve stored document chunks using metadata conditions."""

    def __init__(self, vector_store: VectorStore):
        if vector_store is None:
            raise ValueError("Vector store must not be None")

        self.vector_store = vector_store

    @staticmethod
    def build_filter(
        conditions: dict[str, Any],
        operator: str = "and"
    ) -> dict:
        """Build a ChromaDB metadata filter."""

        if not isinstance(conditions, dict) or not conditions:
            raise ValueError("Filter conditions must not be empty")

        if operator not in ("and", "or"):
            raise ValueError("Operator must be 'and' or 'or'")

        filters = []

        for key, value in conditions.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError("Metadata keys must be non-empty strings")

            if value is None:
                raise ValueError(
                    f"Metadata filter value for '{key}' must not be None"
                )

            if isinstance(value, (str, int, float, bool)):
                filters.append({key: {"$eq": value}})
            else:
                raise TypeError(
                    f"Unsupported metadata filter value for '{key}'"
                )

        if len(filters) == 1:
            return filters[0]

        logical_operator = "$and" if operator == "and" else "$or"

        return {logical_operator: filters}

    def filter(
        self,
        conditions: dict[str, Any],
        operator: str = "and",
        limit: int | None = None
    ) -> dict:
        """Retrieve chunks matching the supplied metadata conditions."""

        if limit is not None:
            if not isinstance(limit, int) or isinstance(limit, bool):
                raise TypeError("Limit must be an integer")

            if limit <= 0:
                raise ValueError("Limit must be greater than zero")

        where = self.build_filter(conditions, operator)

        return self.vector_store.collection.get(
            where=where,
            limit=limit,
            include=["documents", "metadatas"]
        )

    def filter_by_document_id(self, document_id: str) -> dict:
        """Retrieve chunks belonging to one document."""

        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("Document ID must not be empty")

        return self.filter({"document_id": document_id})

    def filter_by_file_type(self, file_type: str) -> dict:
        """Retrieve chunks belonging to a particular file type."""

        if not isinstance(file_type, str) or not file_type.strip():
            raise ValueError("File type must not be empty")

        return self.filter({"file_type": file_type.lower().lstrip(".")})

    def filter_by_filename(self, filename: str) -> dict:
        """Retrieve chunks belonging to an original filename."""

        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("Filename must not be empty")

        return self.filter({"original_filename": filename})
