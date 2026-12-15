import pytest

from pypdf import PdfWriter

from aura.knowledge.document_validator import DocumentValidator


def test_valid_txt_document(tmp_path):
    file_path = tmp_path / "notes.txt"
    file_path.write_text("AURA knowledge", encoding="utf-8")

    result = DocumentValidator().validate(file_path)

    assert result.is_valid is True
    assert result.errors == ()
    assert result.file_type == "txt"


def test_valid_markdown_document(tmp_path):
    file_path = tmp_path / "notes.md"
    file_path.write_text("# AURA\nKnowledge", encoding="utf-8")

    result = DocumentValidator().validate(file_path)

    assert result.is_valid is True


def test_missing_document(tmp_path):
    result = DocumentValidator().validate(
        tmp_path / "missing.txt"
    )

    assert result.is_valid is False
    assert "Document does not exist" in result.errors


def test_empty_document(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_bytes(b"")

    result = DocumentValidator().validate(file_path)

    assert result.is_valid is False
    assert "Document is empty" in result.errors


def test_unsupported_format(tmp_path):
    file_path = tmp_path / "notes.docx"
    file_path.write_bytes(b"Some content")

    result = DocumentValidator().validate(file_path)

    assert result.is_valid is False
    assert "Unsupported document format" in result.errors


def test_invalid_pdf(tmp_path):
    file_path = tmp_path / "invalid.pdf"
    file_path.write_bytes(b"Not a valid PDF")

    result = DocumentValidator().validate(file_path)

    assert result.is_valid is False
    assert "Invalid or corrupted PDF file" in result.errors


def test_blank_pdf_rejected(tmp_path):
    file_path = tmp_path / "blank.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)

    with file_path.open("wb") as file:
        writer.write(file)

    result = DocumentValidator().validate(file_path)

    assert result.is_valid is False
    assert "PDF contains no extractable text" in result.errors


def test_text_file_with_invalid_encoding(tmp_path):
    file_path = tmp_path / "invalid.txt"
    file_path.write_bytes(b"\xff\xfe\xfa")

    result = DocumentValidator().validate(file_path)

    assert result.is_valid is False
    assert "Document must use UTF-8 encoding" in result.errors


def test_validation_returns_file_information(tmp_path):
    file_path = tmp_path / "notes.txt"
    content = b"AURA"

    file_path.write_bytes(content)

    result = DocumentValidator().validate(file_path)

    assert result.filename == "notes.txt"
    assert result.file_size == len(content)
    assert result.file_type == "txt"


def test_directory_rejected(tmp_path):
    directory = tmp_path / "documents"
    directory.mkdir()

    result = DocumentValidator().validate(directory)

    assert result.is_valid is False
    assert "Path is not a file" in result.errors