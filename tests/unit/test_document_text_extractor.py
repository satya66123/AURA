import pytest

from pypdf import PdfWriter

from aura.knowledge.document_text_extractor import (
    DocumentTextExtractor
)


def test_extract_txt_file(tmp_path):
    file_path = tmp_path / "notes.txt"
    file_path.write_text("Hello AURA", encoding="utf-8")

    extractor = DocumentTextExtractor()

    assert extractor.extract(file_path) == "Hello AURA"


def test_extract_markdown_file(tmp_path):
    file_path = tmp_path / "notes.md"
    file_path.write_text(
        "# AURA\nKnowledge Integration",
        encoding="utf-8"
    )

    extractor = DocumentTextExtractor()

    assert extractor.extract(file_path) == (
        "# AURA\nKnowledge Integration"
    )


def test_extract_pdf_file(tmp_path):
    file_path = tmp_path / "notes.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)

    with file_path.open("wb") as file:
        writer.write(file)

    extractor = DocumentTextExtractor()

    assert extractor.extract(file_path) == ""


def test_missing_file_rejected(tmp_path):
    extractor = DocumentTextExtractor()

    with pytest.raises(FileNotFoundError):
        extractor.extract(tmp_path / "missing.txt")


def test_unsupported_file_rejected(tmp_path):
    file_path = tmp_path / "notes.docx"
    file_path.write_text("Content")

    extractor = DocumentTextExtractor()

    with pytest.raises(ValueError, match="Unsupported"):
        extractor.extract(file_path)


def test_extract_empty_txt_file(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("", encoding="utf-8")

    extractor = DocumentTextExtractor()

    assert extractor.extract(file_path) == ""


def test_pdf_with_invalid_content_rejected(tmp_path):
    file_path = tmp_path / "invalid.pdf"
    file_path.write_bytes(b"Not a real PDF")

    extractor = DocumentTextExtractor()

    with pytest.raises(Exception):
        extractor.extract(file_path)