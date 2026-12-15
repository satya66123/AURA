
import pytest

from aura.knowledge.context_builder import (
    BuiltContext,
    ContextBuilder,
    ContextSource
)
from aura.knowledge.vector_search import SearchResult


@pytest.fixture
def builder():
    return ContextBuilder()


@pytest.fixture
def results():
    return [
        SearchResult(
            "doc-1_0",
            "AURA is an AI assistant.",
            {
                "document_id": "doc-1",
                "original_filename": "aura.txt"
            },
            0.1,
            0.9
        ),
        SearchResult(
            "doc-2_0",
            "MCP connects AI models with tools.",
            {
                "document_id": "doc-2",
                "original_filename": "mcp.pdf"
            },
            0.2,
            0.8
        )
    ]


def test_builder_initialization():
    builder = ContextBuilder(max_context_length=500)

    assert builder.max_context_length == 500


def test_reject_invalid_max_context_length():
    with pytest.raises(ValueError):
        ContextBuilder(max_context_length=0)


def test_reject_non_integer_max_context_length():
    with pytest.raises(TypeError):
        ContextBuilder(max_context_length=10.5)


def test_build_returns_built_context(builder, results):
    context = builder.build(results)

    assert isinstance(context, BuiltContext)


def test_build_includes_document_text(builder, results):
    context = builder.build(results)

    assert "AURA is an AI assistant." in context.context
    assert "MCP connects AI models with tools." in context.context


def test_build_includes_source_information(builder, results):
    context = builder.build(results)

    assert "aura.txt" in context.context
    assert "mcp.pdf" in context.context
    assert "doc-1" in context.context


def test_build_returns_source_objects(builder, results):
    context = builder.build(results)

    assert len(context.sources) == 2
    assert isinstance(context.sources[0], ContextSource)


def test_build_returns_chunk_count(builder, results):
    context = builder.build(results)

    assert context.chunk_count == 2


def test_build_empty_results(builder):
    context = builder.build([])

    assert context.context == ""
    assert context.sources == []
    assert context.chunk_count == 0


def test_build_skips_empty_chunk(builder):
    result = SearchResult(
        "doc-1_0",
        "   ",
        {"document_id": "doc-1"},
        0.1,
        0.9
    )

    context = builder.build([result])

    assert context.chunk_count == 0


def test_build_respects_maximum_context_length(results):
    builder = ContextBuilder(max_context_length=100)

    context = builder.build(results)

    assert len(context.context) <= 100


def test_build_truncates_large_chunk():
    builder = ContextBuilder(max_context_length=100)

    result = SearchResult(
        "doc-1_0",
        "A" * 500,
        {
            "document_id": "doc-1",
            "original_filename": "large.txt"
        },
        0.1,
        0.9
    )

    context = builder.build([result])

    assert len(context.context) <= 100
    assert context.chunk_count == 1


def test_build_uses_unknown_source_metadata(builder):
    result = SearchResult(
        "chunk-1",
        "Some document content.",
        {},
        0.1,
        0.9
    )

    context = builder.build([result])

    assert "unknown" in context.context
    assert context.sources[0].document_id == "unknown"


def test_build_rejects_non_list_results(builder):
    with pytest.raises(TypeError):
        builder.build("invalid")


def test_build_rejects_invalid_result_type(builder):
    with pytest.raises(TypeError):
        builder.build(["invalid"])


def test_build_rejects_invalid_metadata(builder):
    result = SearchResult(
        "chunk-1",
        "Some content.",
        None,
        0.1,
        0.9
    )

    with pytest.raises(ValueError, match="metadata"):
        builder.build([result])
