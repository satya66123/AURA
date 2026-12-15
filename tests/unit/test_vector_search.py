
from unittest.mock import Mock

import pytest

from aura.knowledge.document_chunker import DocumentChunk
from aura.knowledge.embedding_generator import EmbeddingGenerator
from aura.knowledge.vector_search import VectorSearch
from aura.knowledge.vector_store import VectorStore


@pytest.fixture
def vector_store(tmp_path):
    store = VectorStore(tmp_path / "vector_db")

    chunks = [
        DocumentChunk(0, "Python is a programming language.", 0, 34),
        DocumentChunk(1, "MCP connects AI models with tools.", 35, 69),
        DocumentChunk(2, "AURA is an AI assistant.", 70, 94)
    ]

    embeddings = [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0]
    ]

    store.add_chunks("doc-1", chunks, embeddings)

    return store


@pytest.fixture
def embedding_generator():
    generator = Mock(spec=EmbeddingGenerator)
    generator.generate_embedding.return_value = [1.0, 0.0, 0.0]
    return generator


@pytest.fixture
def vector_search(vector_store, embedding_generator):
    return VectorSearch(vector_store, embedding_generator)


def test_search_returns_results(vector_search):
    results = vector_search.search("Python programming")

    assert len(results) > 0


def test_search_returns_search_result_objects(vector_search):
    results = vector_search.search("Python programming")

    assert results
    assert results[0].chunk_id
    assert results[0].text
    assert isinstance(results[0].metadata, dict)


def test_search_returns_distance_and_similarity(vector_search):
    results = vector_search.search("Python programming")

    assert isinstance(results[0].distance, float)
    assert results[0].similarity == pytest.approx(
        1.0 - results[0].distance
    )


def test_search_uses_embedding_generator(
    vector_search, embedding_generator
):
    vector_search.search("Python programming")

    embedding_generator.generate_embedding.assert_called_once_with(
        "Python programming"
    )


def test_search_respects_top_k(vector_search):
    results = vector_search.search("AI", top_k=2)

    assert len(results) == 2


def test_search_limits_top_k_to_available_chunks(vector_search):
    results = vector_search.search("AI", top_k=10)

    assert len(results) == 3


def test_search_rejects_empty_query(vector_search):
    with pytest.raises(ValueError, match="must not be empty"):
        vector_search.search("")


def test_search_rejects_non_string_query(vector_search):
    with pytest.raises(TypeError, match="Query must be a string"):
        vector_search.search(123)


def test_search_rejects_invalid_top_k(vector_search):
    with pytest.raises(ValueError, match="greater than zero"):
        vector_search.search("AI", top_k=0)


def test_search_rejects_non_integer_top_k(vector_search):
    with pytest.raises(TypeError, match="must be an integer"):
        vector_search.search("AI", top_k=1.5)


def test_search_rejects_boolean_top_k(vector_search):
    with pytest.raises(TypeError, match="must be an integer"):
        vector_search.search("AI", top_k=True)


def test_search_empty_collection(tmp_path):
    store = VectorStore(tmp_path / "empty_db")
    generator = Mock(spec=EmbeddingGenerator)

    search = VectorSearch(store, generator)

    assert search.search("AI") == []

    generator.generate_embedding.assert_not_called()


def test_search_rejects_none_vector_store(embedding_generator):
    with pytest.raises(ValueError, match="Vector store"):
        VectorSearch(None, embedding_generator)


def test_search_rejects_none_embedding_generator(vector_store):
    with pytest.raises(ValueError, match="Embedding generator"):
        VectorSearch(vector_store, None)


def test_search_returns_document_metadata(vector_search):
    results = vector_search.search("Python")

    assert results[0].metadata["document_id"] == "doc-1"
