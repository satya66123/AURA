from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from uuid import uuid4


@dataclass(frozen=True)
class DocumentUploadResult:
    """Information returned after a successful document upload."""

    document_id: str
    original_filename: str
    stored_filename: str
    file_path: Path
    file_size: int
    file_type: str


class DocumentUpload:
    """Upload and store supported documents for AURA."""

    SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}

    def __init__(self, upload_dir: Path):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def upload(
        self,
        filename: str,
        content: bytes
    ) -> DocumentUploadResult:
        """Validate basic upload requirements and save a document."""

        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("Filename must not be empty")

        # Reject path components for both Windows and POSIX paths.
        if (
            Path(filename).name != filename
            or PureWindowsPath(filename).name != filename
            or "\x00" in filename
        ):
            raise ValueError("Invalid filename")

        extension = Path(filename).suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ValueError("Unsupported document format")

        if not isinstance(content, bytes):
            raise TypeError("Document content must be bytes")

        if not content:
            raise ValueError("Document content must not be empty")

        document_id = uuid4().hex
        stored_filename = f"{document_id}{extension}"
        file_path = self.upload_dir / stored_filename

        file_path.write_bytes(content)

        return DocumentUploadResult(
            document_id=document_id,
            original_filename=filename,
            stored_filename=stored_filename,
            file_path=file_path,
            file_size=len(content),
            file_type=extension.lstrip(".")
        )