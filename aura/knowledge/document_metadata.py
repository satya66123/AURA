from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from aura.storage.json_storage import JSONStorage


@dataclass(frozen=True)
class DocumentMetadata:
    """Metadata associated with an uploaded document."""

    document_id: str
    original_filename: str
    stored_filename: str
    file_type: str
    file_size: int
    uploaded_at: str
    file_path: str


class DocumentMetadataManager:
    """Manage document metadata using JSON storage."""

    STORAGE_FILENAME = "documents.json"

    def __init__(self, metadata_dir: Path):
        self.storage = JSONStorage(metadata_dir)

        if self._metadata_file_exists():
            self._load_documents()
        else:
            self.storage.save(self.STORAGE_FILENAME, {})

    def _metadata_file_exists(self) -> bool:
        return (
            self.storage.storage_dir / self.STORAGE_FILENAME
        ).exists()

    def _load_documents(self) -> dict:
        documents = self.storage.load(self.STORAGE_FILENAME)

        if not isinstance(documents, dict):
            raise ValueError("Invalid document metadata storage")

        return documents

    def register(
        self,
        document_id: str,
        original_filename: str,
        stored_filename: str,
        file_type: str,
        file_size: int,
        file_path: Path
    ) -> DocumentMetadata:
        """Register metadata for an uploaded document."""

        if not document_id or not document_id.strip():
            raise ValueError("Document ID must not be empty")

        if not original_filename or not original_filename.strip():
            raise ValueError("Original filename must not be empty")

        if not stored_filename or not stored_filename.strip():
            raise ValueError("Stored filename must not be empty")

        if file_size < 0:
            raise ValueError("File size cannot be negative")

        documents = self._load_documents()

        if document_id in documents:
            raise ValueError("Document ID already exists")

        metadata = DocumentMetadata(
            document_id=document_id,
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_type=file_type.lower().lstrip("."),
            file_size=file_size,
            uploaded_at=datetime.now(timezone.utc).isoformat(),
            file_path=str(Path(file_path)),
        )

        documents[document_id] = asdict(metadata)

        self.storage.save(self.STORAGE_FILENAME, documents)

        return metadata

    def get(self, document_id: str) -> Optional[DocumentMetadata]:
        """Retrieve metadata by document ID."""

        documents = self._load_documents()
        data = documents.get(document_id)

        if data is None:
            return None

        return DocumentMetadata(**data)

    def list_all(self) -> list[DocumentMetadata]:
        """Return metadata for all registered documents."""

        documents = self._load_documents()

        return [
            DocumentMetadata(**data)
            for data in documents.values()
        ]

    def delete(self, document_id: str) -> bool:
        """Delete metadata without deleting the original document."""

        documents = self._load_documents()

        if document_id not in documents:
            return False

        del documents[document_id]

        self.storage.save(self.STORAGE_FILENAME, documents)

        return True