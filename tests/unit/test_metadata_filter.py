
import pytest

from aura.knowledge.document_chunker import DocumentChunk
from aura.knowledge.metadata_filter import MetadataFilter
from aura.knowledge.vector_store import VectorStore


@pytest.fixture
def metadata_filter(tmp_path):
    store = VectorStore(tmp_path / "vector_db")

    chunks = [
        DocumentChunk(0, "Python programming basics.", 0, 27),
        DocumentChunk(1, "MCP architecture overview.", 28, 54),
        DocumentChunk(0, "AURA agent architecture.", 0, 24)
    ]

    embeddings = [
        [0.1, 0.2, 0.3],
        [0.2, 0.3, 0.4],
        [0.3, 0.4, 0.5]
    ]

    store.add_chunks(
        "doc-1",
        chunks[:2],
        embeddings[:2],
        {"original_filename": "python_notes.txt", "file_type": "txt"}
    )

    store.add_chunks(
        "doc-2",
        chunks[2:],
        embeddings[2:],
        {"original_filename": "aura_guide.pdf", "file_type": "pdf"}
    )

    return MetadataFilter(store)


def test_filter_by_document_id(metadata_filter):
    result = metadata_filter.filter_by_document_id("doc-1")

    assert len(result["ids"]) == 2
    assert all(
        item["document_id"] == "doc-1"
        for item in result["metadatas"]
    )


def test_filter_by_file_type(metadata_filter):
    result = metadata_filter.filter_by_file_type("txt")

    assert len(result["ids"]) == 2
    assert all(
        item["file_type"] == "txt"
        for item in result["metadatas"]
    )


def test_filter_by_file_type_with_dot(metadata_filter):
    result = metadata_filter.filter_by_file_type(".pdf")

    assert len(result["ids"]) == 1
    assert result["metadatas"][0]["file_type"] == "pdf"


def test_filter_by_filename(metadata_filter):
    result = metadata_filter.filter_by_filename("aura_guide.pdf")

    assert len(result["ids"]) == 1
    assert result["metadatas"][0]["original_filename"] == "aura_guide.pdf"


def test_filter_by_multiple_conditions_and(metadata_filter):
    result = metadata_filter.filter(
        {
            "document_id": "doc-1",
            "file_type": "txt"
        },
        operator="and"
    )

    assert len(result["ids"]) == 2


def test_filter_by_multiple_conditions_or(metadata_filter):
    result = metadata_filter.filter(
        {
            "document_id": "doc-1",
            "file_type": "pdf"
        },
        operator="or"
    )

    assert len(result["ids"]) == 3


def test_filter_with_limit(metadata_filter):
    result = metadata_filter.filter(
        {"document_id": "doc-1"},
        limit=1
    )

    assert len(result["ids"]) == 1


def test_filter_without_matches(metadata_filter):
    result = metadata_filter.filter_by_document_id("unknown")

    assert result["ids"] == []


def test_build_single_condition():
    result = MetadataFilter.build_filter({"file_type": "txt"})

    assert result == {"file_type": {"$eq": "txt"}}


def test_build_and_filter():
    result = MetadataFilter.build_filter(
        {"document_id": "doc-1", "file_type": "txt"},
        "and"
    )

    assert "$and" in result
    assert len(result["$and"]) == 2


def test_build_or_filter():
    result = MetadataFilter.build_filter(
        {"document_id": "doc-1", "file_type": "pdf"},
        "or"
    )

    assert "$or" in result
    assert len(result["$or"]) == 2


def test_reject_empty_conditions():
    with pytest.raises(ValueError, match="must not be empty"):
        MetadataFilter.build_filter({})


def test_reject_invalid_operator():
    with pytest.raises(ValueError, match="Operator"):
        MetadataFilter.build_filter(
            {"file_type": "txt"},
            "xor"
        )


def test_reject_invalid_filter_value():
    with pytest.raises(TypeError, match="Unsupported"):
        MetadataFilter.build_filter(
            {"file_type": ["txt", "pdf"]}
        )


def test_reject_invalid_limit(metadata_filter):
    with pytest.raises(ValueError, match="greater than zero"):
        metadata_filter.filter({"file_type": "txt"}, limit=0)


def test_reject_non_integer_limit(metadata_filter):
    with pytest.raises(TypeError, match="Limit must be an integer"):
        metadata_filter.filter({"file_type": "txt"}, limit=1.5)


def test_reject_none_vector_store():
    with pytest.raises(ValueError, match="Vector store"):
        MetadataFilter(None)


def test_reject_empty_document_id(metadata_filter):
    with pytest.raises(ValueError, match="Document ID"):
        metadata_filter.filter_by_document_id("")


def test_reject_empty_file_type(metadata_filter):
    with pytest.raises(ValueError, match="File type"):
        metadata_filter.filter_by_file_type("")


def test_reject_empty_filename(metadata_filter):
    with pytest.raises(ValueError, match="Filename"):
        metadata_filter.filter_by_filename("")
