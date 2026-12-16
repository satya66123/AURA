
from unittest.mock import MagicMock

import pytest

from aura.agents.agent import AIAgent, AgentConfig
from aura.knowledge.context_builder import BuiltContext, ContextBuilder
from aura.knowledge.query_processor import ProcessedQuery, QueryProcessor
from aura.knowledge.retrieval_ranker import RetrievalRanker
from aura.knowledge.vector_search import SearchResult


@pytest.fixture
def rag_dependencies():
    query_processor = MagicMock(spec=QueryProcessor)
    retrieval_ranker = MagicMock(spec=RetrievalRanker)
    context_builder = MagicMock(spec=ContextBuilder)

    results = [
        SearchResult(
            "chunk-1",
            "AURA is an AI assistant.",
            {"document_id": "doc-1"},
            0.1,
            0.9,
        ),
        SearchResult(
            "chunk-2",
            "MCP connects models with tools.",
            {"document_id": "doc-2"},
            0.2,
            0.8,
        ),
    ]

    query_processor.process.return_value = ProcessedQuery(
        original_query="What is AURA?",
        cleaned_query="What is AURA?",
        results=results,
    )

    retrieval_ranker.rank.return_value = results

    built_context = BuiltContext(
        context="AURA is an AI assistant.",
        sources=[],
        chunk_count=1,
    )

    context_builder.build.return_value = built_context

    return (
        query_processor,
        retrieval_ranker,
        context_builder,
        results,
        built_context,
    )


@pytest.fixture
def agent(rag_dependencies):
    query_processor, ranker, builder, _, _ = rag_dependencies

    return AIAgent(
        config=AgentConfig("AURA", "AI assistant"),
        query_processor=query_processor,
        retrieval_ranker=ranker,
        context_builder=builder,
    )


def test_agent_initializes_rag_dependencies(rag_dependencies):
    query_processor, ranker, builder, _, _ = rag_dependencies

    agent = AIAgent(
        AgentConfig("AURA", "AI assistant"),
        query_processor=query_processor,
        retrieval_ranker=ranker,
        context_builder=builder,
    )

    assert agent.query_processor is query_processor
    assert agent.retrieval_ranker is ranker
    assert agent.context_builder is builder


def test_agent_retrieves_knowledge(agent, rag_dependencies):
    query_processor, ranker, builder, results, built_context = (
        rag_dependencies
    )

    context = agent.retrieve_knowledge("What is AURA?")

    query_processor.process.assert_called_once_with(
        "What is AURA?",
        top_k=5,
    )
    ranker.rank.assert_called_once_with(
        results,
        top_k=5,
        min_similarity=None,
    )
    builder.build.assert_called_once_with(results)

    assert context is built_context


def test_agent_uses_custom_top_k(agent, rag_dependencies):
    query_processor, ranker, _, results, _ = rag_dependencies

    agent.retrieve_knowledge("What is AURA?", top_k=3)

    query_processor.process.assert_called_once_with(
        "What is AURA?",
        top_k=3,
    )

    ranker.rank.assert_called_once_with(
        results,
        top_k=3,
        min_similarity=None,
    )


def test_agent_uses_minimum_similarity(agent, rag_dependencies):
    _, ranker, _, results, _ = rag_dependencies

    agent.retrieve_knowledge(
        "What is AURA?",
        min_similarity=0.7,
    )

    ranker.rank.assert_called_once_with(
        results,
        top_k=5,
        min_similarity=0.7,
    )


def test_agent_builds_context_from_ranked_results(
    agent,
    rag_dependencies,
):
    _, ranker, builder, _, built_context = rag_dependencies

    ranked_results = [
        SearchResult(
            "chunk-2",
            "MCP connects models with tools.",
            {"document_id": "doc-2"},
            0.2,
            0.8,
        )
    ]

    ranker.rank.return_value = ranked_results

    context = agent.retrieve_knowledge("Explain MCP")

    builder.build.assert_called_once_with(ranked_results)
    assert context is built_context


def test_agent_rejects_missing_query_processor():
    agent = AIAgent(AgentConfig("AURA", "AI assistant"))

    with pytest.raises(RuntimeError, match="query processor"):
        agent.retrieve_knowledge("What is AURA?")


def test_agent_rejects_missing_retrieval_ranker(rag_dependencies):
    query_processor, _, builder, _, _ = rag_dependencies

    agent = AIAgent(
        AgentConfig("AURA", "AI assistant"),
        query_processor=query_processor,
        context_builder=builder,
    )

    with pytest.raises(RuntimeError, match="retrieval ranker"):
        agent.retrieve_knowledge("What is AURA?")


def test_agent_rejects_missing_context_builder(rag_dependencies):
    query_processor, ranker, _, _, _ = rag_dependencies

    agent = AIAgent(
        AgentConfig("AURA", "AI assistant"),
        query_processor=query_processor,
        retrieval_ranker=ranker,
    )

    with pytest.raises(RuntimeError, match="context builder"):
        agent.retrieve_knowledge("What is AURA?")


def test_agent_status_reports_rag_configuration(agent):
    status = agent.get_status()

    assert status["rag_configured"] is True


def test_agent_status_reports_missing_rag_configuration():
    agent = AIAgent(AgentConfig("AURA", "AI assistant"))

    assert agent.get_status()["rag_configured"] is False


def test_agent_handles_no_relevant_knowledge(
    agent,
    rag_dependencies,
):
    query_processor, ranker, builder, _, _ = rag_dependencies

    ranker.rank.return_value = []

    context = agent.retrieve_knowledge(
        "Unknown topic",
        min_similarity=0.95,
    )

    builder.build.assert_called_once_with([])
    from aura.knowledge.context_builder import BuiltContext
    builder.build.return_value = BuiltContext(
        context="",
        sources=[],
        chunk_count=0,
    )

    assert context.context == "AURA is an AI assistant."
    assert context.chunk_count == 1
    assert context.sources == []