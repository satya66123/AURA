import pytest

from aura.knowledge.context_builder import (
    BuiltContext,
    ContextSource,
)
from aura.knowledge.rag_response_generator import RAGResponse
from aura.knowledge.source_attributor import (
    AttributedResponse,
    SourceAttributor,
)


@pytest.fixture
def response():
    return RAGResponse(
        query="What is AURA?",
        answer="AURA is an AI assistant."
    )


@pytest.fixture
def built_context():
    return BuiltContext(
        context="AURA is an AI assistant.",
        sources=[
            ContextSource(
                chunk_id="chunk-1",
                document_id="doc-1",
                original_filename="guide.pdf",
                similarity=0.95
            ),
            ContextSource(
                chunk_id="chunk-2",
                document_id="doc-2",
                original_filename="notes.txt",
                similarity=0.85
            )
        ],
        chunk_count=2
    )


@pytest.fixture
def attributor():
    return SourceAttributor()


def test_attribute_returns_attributed_response(
    attributor, response, built_context
):
    result = attributor.attribute(response, built_context)

    assert isinstance(result, AttributedResponse)


def test_attribute_preserves_original_answer(
    attributor, response, built_context
):
    result = attributor.attribute(response, built_context)

    assert result.answer == response.answer
    assert result.query == response.query


def test_attribute_numbers_sources_sequentially(
    attributor, response, built_context
):
    result = attributor.attribute(response, built_context)

    assert [source.source_number for source in result.sources] == [1, 2]


def test_attribute_preserves_source_details(
    attributor, response, built_context
):
    result = attributor.attribute(response, built_context)

    first_source = result.sources[0]

    assert first_source.chunk_id == "chunk-1"
    assert first_source.document_id == "doc-1"
    assert first_source.original_filename == "guide.pdf"
    assert first_source.similarity == 0.95


def test_attribute_handles_empty_sources(
    attributor, response
):
    empty_context = BuiltContext(
        context="",
        sources=[],
        chunk_count=0
    )

    result = attributor.attribute(response, empty_context)

    assert result.sources == []


def test_attribute_rejects_invalid_response(
    attributor, built_context
):
    with pytest.raises(TypeError, match="RAGResponse"):
        attributor.attribute("invalid", built_context)


def test_attribute_rejects_invalid_context(
    attributor, response
):
    with pytest.raises(TypeError, match="BuiltContext"):
        attributor.attribute(response, "invalid")


def test_attribute_rejects_invalid_source(
    attributor, response
):
    invalid_context = BuiltContext(
        context="Some context",
        sources=["invalid"],
        chunk_count=1
    )

    with pytest.raises(TypeError, match="ContextSource"):
        attributor.attribute(response, invalid_context)