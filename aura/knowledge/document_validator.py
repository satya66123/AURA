from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass(frozen=True)
class DocumentValidationResult:
    """Result of document validation."""

    is_valid: bool
    filename: str
    file_type: str
    file_size: int
    errors: tuple[str, ...]


class DocumentValidator:
    """Validate uploaded documents before text processing."""

    SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}

    def validate(self, file_path: Path) -> DocumentValidationResult:
        """Validate document existence, format and content."""

        file_path = Path(file_path)
        errors = []

        if not file_path.exists():
            return DocumentValidationResult(
                is_valid=False,
                filename=file_path.name,
                file_type=file_path.suffix.lower().lstrip("."),
                file_size=0,
                errors=("Document does not exist",)
            )

        if not file_path.is_file():
            return DocumentValidationResult(
                is_valid=False,
                filename=file_path.name,
                file_type=file_path.suffix.lower().lstrip("."),
                file_size=0,
                errors=("Path is not a file",)
            )

        extension = file_path.suffix.lower()
        file_type = extension.lstrip(".")
        file_size = file_path.stat().st_size

        if extension not in self.SUPPORTED_EXTENSIONS:
            errors.append("Unsupported document format")

        if file_size == 0:
            errors.append("Document is empty")

        elif extension == ".pdf":
            self._validate_pdf(file_path, errors)

        elif extension in {".txt", ".md"}:
            self._validate_text_file(file_path, errors)

        return DocumentValidationResult(
            is_valid=not errors,
            filename=file_path.name,
            file_type=file_type,
            file_size=file_size,
            errors=tuple(errors)
        )

    @staticmethod
    def _validate_pdf(file_path: Path, errors: list[str]) -> None:
        """Check whether the PDF can be opened and contains text."""

        try:
            reader = PdfReader(str(file_path))

            if reader.is_encrypted:
                errors.append("Encrypted PDF is not supported")
                return

            if not reader.pages:
                errors.append("PDF contains no pages")
                return

            extracted_text = "".join(
                page.extract_text() or ""
                for page in reader.pages
            )

            if not extracted_text.strip():
                errors.append("PDF contains no extractable text")

        except Exception:
            errors.append("Invalid or corrupted PDF file")

    @staticmethod
    def _validate_text_file(
        file_path: Path,
        errors: list[str]
    ) -> None:
        """Check text-file encoding and content."""

        try:
            content = file_path.read_text(encoding="utf-8")

            if not content.strip():
                errors.append("Document contains no text")

        except UnicodeDecodeError:
            errors.append("Document must use UTF-8 encoding")

        except OSError:
            errors.append("Document cannot be read")