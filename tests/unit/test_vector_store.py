
import pytest

from aura.knowledge.document_chunker import DocumentChunk
from aura.knowledge.vector_store import VectorStore


@pytest.fixture
def store(tmp_path):
    return VectorStore(tmp_path / "vector_db")


@pytest.fixture
def chunks():
    return [
        DocumentChunk(0, "AURA is an AI assistant.", 0, 25),
        DocumentChunk(1, "AURA supports MCP tools.", 20, 45)
    ]


@pytest.fixture
def embeddings():
    return [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ]


def test_store_initialization(store):
    assert store.count() == 0


def test_add_chunks(store, chunks, embeddings):
    ids = store.add_chunks("doc-1", chunks, embeddings)

    assert len(ids) == 2
    assert store.count() == 2


def test_chunk_ids_include_document_id(store, chunks, embeddings):
    ids = store.add_chunks("doc-1", chunks, embeddings)

    assert ids == ["doc-1_0", "doc-1_1"]


def test_store_document_metadata(store, chunks, embeddings):
    store.add_chunks(
        "doc-1",
        chunks,
        embeddings,
        {"original_filename": "notes.txt", "file_type": "txt"}
    )

    result = store.get_document_chunks("doc-1")

    assert len(result["ids"]) == 2
    assert result["metadatas"][0]["original_filename"] == "notes.txt"
    assert result["metadatas"][0]["document_id"] == "doc-1"


def test_retrieve_document_chunks(store, chunks, embeddings):
    store.add_chunks("doc-1", chunks, embeddings)

    result = store.get_document_chunks("doc-1")

    assert len(result["documents"]) == 2
    assert "AURA is an AI assistant." in result["documents"]


def test_retrieve_unknown_document(store):
    result = store.get_document_chunks("unknown")

    assert result["ids"] == []


def test_delete_document(store, chunks, embeddings):
    store.add_chunks("doc-1", chunks, embeddings)

    assert store.delete_document("doc-1") is True
    assert store.count() == 0


def test_delete_unknown_document(store):
    assert store.delete_document("unknown") is False


def test_store_empty_chunks(store):
    assert store.add_chunks("doc-1", [], []) == []
    assert store.count() == 0


def test_reject_mismatched_chunk_and_embedding_counts(
    store, chunks, embeddings
):
    with pytest.raises(ValueError, match="count must match"):
        store.add_chunks("doc-1", chunks, embeddings[:1])


def test_reject_empty_document_id(store, chunks, embeddings):
    with pytest.raises(ValueError):
        store.add_chunks("", chunks, embeddings)


def test_reject_invalid_embedding(store, chunks):
    with pytest.raises(ValueError):
        store.add_chunks("doc-1", chunks, [[0.1, 0.2], []])


def test_reject_invalid_metadata(store, chunks, embeddings):
    with pytest.raises(TypeError):
        store.add_chunks(
            "doc-1",
            chunks,
            embeddings,
            {"extra": ["unsupported"]}
        )


def test_reject_reserved_metadata_keys(store, chunks, embeddings):
    with pytest.raises(ValueError, match="reserved"):
        store.add_chunks(
            "doc-1",
            chunks,
            embeddings,
            {"document_id": "another-document"}
        )


def test_upsert_existing_chunks(store, chunks, embeddings):
    store.add_chunks("doc-1", chunks, embeddings)

    updated_chunks = [
        DocumentChunk(0, "Updated AURA content.", 0, 21)
    ]

    store.add_chunks("doc-1", updated_chunks, [[0.7, 0.8, 0.9]])

    assert store.count() == 2
    result = store.get_document_chunks("doc-1")
    assert "Updated AURA content." in result["documents"]


def test_storage_persists_after_reopening(tmp_path, chunks, embeddings):
    database_path = tmp_path / "persistent_db"

    first_store = VectorStore(database_path)
    first_store.add_chunks("doc-1", chunks, embeddings)

    second_store = VectorStore(database_path)

    assert second_store.count() == 2
    assert len(second_store.get_document_chunks("doc-1")["ids"]) == 2


def test_delete_only_selected_document(store, chunks, embeddings):
    store.add_chunks("doc-1", chunks, embeddings)
    store.add_chunks("doc-2", chunks, embeddings)

    assert store.delete_document("doc-1") is True
    assert store.count() == 2
    assert len(store.get_document_chunks("doc-2")["ids"]) == 2
