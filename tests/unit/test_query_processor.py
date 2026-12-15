
from unittest.mock import Mock

import pytest

from aura.knowledge.query_processor import QueryProcessor, ProcessedQuery
from aura.knowledge.text_cleaner import TextCleaner
from aura.knowledge.vector_search import SearchResult, VectorSearch


@pytest.fixture
def vector_search():
    search = Mock(spec=VectorSearch)
    search.search.return_value = [
        SearchResult(
            chunk_id="doc-1_0",
            text="AURA is an AI assistant.",
            metadata={"document_id": "doc-1"},
            distance=0.1,
            similarity=0.9
        )
    ]
    return search


@pytest.fixture
def processor(vector_search):
    return QueryProcessor(vector_search)


def test_processor_initialization(vector_search):
    processor = QueryProcessor(vector_search)

    assert processor.vector_search is vector_search
    assert isinstance(processor.text_cleaner, TextCleaner)


def test_processor_rejects_none_vector_search():
    with pytest.raises(ValueError, match="Vector search"):
        QueryProcessor(None)


def test_process_returns_processed_query(processor):
    result = processor.process("What is AURA?")

    assert isinstance(result, ProcessedQuery)


def test_process_preserves_original_query(processor):
    query = "  What is AURA?  "

    result = processor.process(query)

    assert result.original_query == query


def test_process_cleans_query(processor):
    result = processor.process("  What   is AURA?  ")

    assert result.cleaned_query == "What is AURA?"


def test_process_calls_vector_search(
    processor, vector_search
):
    processor.process("What is AURA?")

    vector_search.search.assert_called_once_with(
        "What is AURA?",
        top_k=5
    )


def test_process_uses_custom_top_k(
    processor, vector_search
):
    processor.process("What is AURA?", top_k=3)

    vector_search.search.assert_called_once_with(
        "What is AURA?",
        top_k=3
    )


def test_process_returns_retrieved_results(processor):
    result = processor.process("What is AURA?")

    assert len(result.results) == 1
    assert result.results[0].chunk_id == "doc-1_0"


def test_process_empty_query(processor):
    with pytest.raises(ValueError, match="must not be empty"):
        processor.process("")


def test_process_whitespace_query(processor):
    with pytest.raises(ValueError, match="must not be empty"):
        processor.process("   ")


def test_process_non_string_query(processor):
    with pytest.raises(TypeError, match="Query must be a string"):
        processor.process(123)


def test_process_invalid_top_k(processor):
    with pytest.raises(ValueError, match="greater than zero"):
        processor.process("AURA", top_k=0)


def test_process_non_integer_top_k(processor):
    with pytest.raises(TypeError, match="top_k"):
        processor.process("AURA", top_k=1.5)


def test_process_boolean_top_k(processor):
    with pytest.raises(TypeError, match="top_k"):
        processor.process("AURA", top_k=True)


def test_process_empty_query_after_cleaning(vector_search):
    cleaner = Mock(spec=TextCleaner)
    cleaner.clean.return_value = ""

    processor = QueryProcessor(vector_search, cleaner)

    with pytest.raises(ValueError, match="after cleaning"):
        processor.process("Some query")

    vector_search.search.assert_not_called()
