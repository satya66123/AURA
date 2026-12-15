from pathlib import Path

from pypdf import PdfReader


class DocumentTextExtractor:
    """Extract text from supported AURA documents."""

    SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}

    def extract(self, file_path: Path) -> str:
        """Extract text from a PDF, TXT or Markdown document."""

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(file_path)

        extension = file_path.suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ValueError("Unsupported document format")

        if extension == ".pdf":
            return self._extract_pdf(file_path)

        return self._extract_text_file(file_path)

    @staticmethod
    def _extract_pdf(file_path: Path) -> str:
        """Extract text from all pages of a PDF."""

        reader = PdfReader(str(file_path))

        extracted_pages = []

        for page in reader.pages:
            extracted_pages.append(page.extract_text() or "")

        return "\n".join(extracted_pages).strip()

    @staticmethod
    def _extract_text_file(file_path: Path) -> str:
        """Read TXT or Markdown content."""

        return file_path.read_text(encoding="utf-8")