import pytest

from aura.knowledge.document_metadata import (
    DocumentMetadataManager
)


def create_manager(tmp_path):
    return DocumentMetadataManager(tmp_path / "metadata")


def register_document(manager, file_path):
    return manager.register(
        document_id="doc-001",
        original_filename="notes.txt",
        stored_filename="doc-001.txt",
        file_type="txt",
        file_size=100,
        file_path=file_path
    )


def test_metadata_directory_created(tmp_path):
    manager = create_manager(tmp_path)

    assert manager.storage.storage_dir.exists()


def test_register_document_metadata(tmp_path):
    manager = create_manager(tmp_path)

    metadata = register_document(
        manager,
        tmp_path / "documents" / "doc-001.txt"
    )

    assert metadata.document_id == "doc-001"
    assert metadata.original_filename == "notes.txt"
    assert metadata.file_type == "txt"
    assert metadata.file_size == 100
    assert metadata.uploaded_at


def test_retrieve_document_metadata(tmp_path):
    manager = create_manager(tmp_path)

    register_document(manager, tmp_path / "doc-001.txt")

    metadata = manager.get("doc-001")

    assert metadata is not None
    assert metadata.document_id == "doc-001"


def test_missing_document_returns_none(tmp_path):
    manager = create_manager(tmp_path)

    assert manager.get("missing") is None


def test_list_all_documents(tmp_path):
    manager = create_manager(tmp_path)

    register_document(manager, tmp_path / "doc-001.txt")

    documents = manager.list_all()

    assert len(documents) == 1
    assert documents[0].document_id == "doc-001"


def test_delete_document_metadata(tmp_path):
    manager = create_manager(tmp_path)

    register_document(manager, tmp_path / "doc-001.txt")

    assert manager.delete("doc-001") is True
    assert manager.get("doc-001") is None


def test_delete_missing_metadata(tmp_path):
    manager = create_manager(tmp_path)

    assert manager.delete("missing") is False


def test_duplicate_document_id_rejected(tmp_path):
    manager = create_manager(tmp_path)

    register_document(manager, tmp_path / "doc-001.txt")

    with pytest.raises(ValueError, match="already exists"):
        register_document(manager, tmp_path / "doc-001.txt")


def test_invalid_document_id_rejected(tmp_path):
    manager = create_manager(tmp_path)

    with pytest.raises(ValueError, match="Document ID"):
        manager.register(
            "",
            "notes.txt",
            "doc.txt",
            "txt",
            100,
            tmp_path / "doc.txt"
        )


def test_negative_file_size_rejected(tmp_path):
    manager = create_manager(tmp_path)

    with pytest.raises(ValueError, match="negative"):
        manager.register(
            "doc-002",
            "notes.txt",
            "doc-002.txt",
            "txt",
            -1,
            tmp_path / "doc.txt"
        )


def test_metadata_persists_after_reinitialization(tmp_path):
    manager = create_manager(tmp_path)

    register_document(manager, tmp_path / "doc-001.txt")

    new_manager = create_manager(tmp_path)

    metadata = new_manager.get("doc-001")

    assert metadata is not None
    assert metadata.original_filename == "notes.txt"


def test_delete_metadata_does_not_delete_original_file(tmp_path):
    manager = create_manager(tmp_path)

    original_file = tmp_path / "doc-001.txt"
    original_file.write_text("AURA document", encoding="utf-8")

    register_document(manager, original_file)

    assert manager.delete("doc-001") is True
    assert original_file.exists()