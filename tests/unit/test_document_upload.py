import pytest

from aura.knowledge.document_upload import DocumentUpload


def test_upload_directory_created(tmp_path):
    upload_dir = tmp_path / "documents"

    DocumentUpload(upload_dir)

    assert upload_dir.exists()


@pytest.mark.parametrize(
    "filename",
    ["notes.pdf", "notes.txt", "notes.md"]
)
def test_upload_supported_document(filename, tmp_path):
    uploader = DocumentUpload(tmp_path / "documents")
    content = b"AURA document content"

    result = uploader.upload(filename, content)

    assert result.file_path.exists()
    assert result.file_path.read_bytes() == content
    assert result.original_filename == filename
    assert result.file_size == len(content)


def test_upload_returns_document_information(tmp_path):
    uploader = DocumentUpload(tmp_path / "documents")

    result = uploader.upload("notes.txt", b"Hello AURA")

    assert result.document_id
    assert result.stored_filename.endswith(".txt")
    assert result.file_type == "txt"


def test_each_upload_gets_unique_filename(tmp_path):
    uploader = DocumentUpload(tmp_path / "documents")

    first = uploader.upload("notes.txt", b"First")
    second = uploader.upload("notes.txt", b"Second")

    assert first.document_id != second.document_id
    assert first.file_path != second.file_path
    assert first.file_path.read_bytes() == b"First"
    assert second.file_path.read_bytes() == b"Second"


def test_unsupported_extension_rejected(tmp_path):
    uploader = DocumentUpload(tmp_path / "documents")

    with pytest.raises(ValueError, match="Unsupported"):
        uploader.upload("notes.docx", b"Content")


def test_empty_filename_rejected(tmp_path):
    uploader = DocumentUpload(tmp_path / "documents")

    with pytest.raises(ValueError):
        uploader.upload("", b"Content")


def test_empty_content_rejected(tmp_path):
    uploader = DocumentUpload(tmp_path / "documents")

    with pytest.raises(ValueError, match="empty"):
        uploader.upload("notes.txt", b"")


def test_non_bytes_content_rejected(tmp_path):
    uploader = DocumentUpload(tmp_path / "documents")

    with pytest.raises(TypeError):
        uploader.upload("notes.txt", "Text content")


@pytest.mark.parametrize(
    "filename",
    [
        "../notes.txt",
        "folder/notes.txt",
        r"..\notes.txt",
        r"C:\temp\notes.txt"
    ]
)
def test_path_traversal_filename_rejected(filename, tmp_path):
    uploader = DocumentUpload(tmp_path / "documents")

    with pytest.raises(ValueError, match="Invalid filename"):
        uploader.upload(filename, b"Content")


def test_uppercase_extension_supported(tmp_path):
    uploader = DocumentUpload(tmp_path / "documents")

    result = uploader.upload("notes.PDF", b"PDF content")

    assert result.file_path.exists()
    assert result.file_path.suffix == ".pdf"