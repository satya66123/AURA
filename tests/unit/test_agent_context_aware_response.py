
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from aura.agents.agent import AIAgent, AgentConfig
from aura.agents.reasoning import AgentDecision
from aura.knowledge.context_builder import BuiltContext


@pytest.fixture
def agent_dependencies():
    query_processor = MagicMock()
    retrieval_ranker = MagicMock()
    context_builder = MagicMock()
    reasoner = MagicMock()

    query_processor.process.return_value = SimpleNamespace(
        results=["raw-result"]
    )

    retrieval_ranker.rank.return_value = ["ranked-result"]

    context_builder.build.return_value = BuiltContext(
        context="MCP allows AI applications to connect with external tools.",
        sources=[{"source": "mcp-guide.pdf"}],
        chunk_count=1,
    )

    reasoner.reason.return_value = AgentDecision(
        action="MCP connects AI applications with external tools.",
        explanation="The answer uses the retrieved MCP documentation.",
    )

    agent = AIAgent(
        config=AgentConfig(
            name="AURA",
            description="AI Unified Reasoning Assistant",
        ),
        query_processor=query_processor,
        retrieval_ranker=retrieval_ranker,
        context_builder=context_builder,
        reasoner=reasoner,
    )

    return agent, query_processor, retrieval_ranker, context_builder, reasoner


def test_generates_context_aware_response(agent_dependencies):
    agent, _, _, _, reasoner = agent_dependencies

    result = agent.generate_context_aware_response(
        user_request="What is MCP?",
        provider_name="ollama",
        model_name="qwen2.5:1.5b",
    )

    assert result["decision"].action.startswith("MCP connects")
    reasoner.reason.assert_called_once()


def test_injects_retrieved_context_into_reasoning(agent_dependencies):
    agent, _, _, _, reasoner = agent_dependencies

    agent.generate_context_aware_response(
        user_request="Explain MCP",
        provider_name="ollama",
        model_name="qwen2.5:1.5b",
    )

    reasoning_request = reasoner.reason.call_args.kwargs["request"]

    assert reasoning_request.goal == "Explain MCP"
    assert "MCP allows AI applications" in reasoning_request.context


def test_returns_retrieved_sources(agent_dependencies):
    agent, _, _, _, _ = agent_dependencies

    result = agent.generate_context_aware_response(
        user_request="Explain MCP",
        provider_name="ollama",
        model_name="qwen2.5:1.5b",
    )

    assert result["sources"] == [{"source": "mcp-guide.pdf"}]
    assert result["chunk_count"] == 1


def test_passes_provider_and_model_to_reasoner(agent_dependencies):
    agent, _, _, _, reasoner = agent_dependencies

    agent.generate_context_aware_response(
        user_request="Explain MCP",
        provider_name="ollama",
        model_name="qwen2.5:1.5b",
    )

    assert reasoner.reason.call_args.kwargs["provider_name"] == "ollama"
    assert reasoner.reason.call_args.kwargs["model_name"] == "qwen2.5:1.5b"


def test_passes_retrieval_top_k(agent_dependencies):
    agent, query_processor, retrieval_ranker, _, _ = agent_dependencies

    agent.generate_context_aware_response(
        user_request="Explain MCP",
        provider_name="ollama",
        model_name="qwen2.5:1.5b",
        top_k=3,
    )

    query_processor.process.assert_called_once_with(
        "Explain MCP",
        top_k=3,
    )

    assert retrieval_ranker.rank.call_args.kwargs["top_k"] == 3


def test_rejects_empty_user_request(agent_dependencies):
    agent, _, _, _, reasoner = agent_dependencies

    with pytest.raises(ValueError, match="User request cannot be empty"):
        agent.generate_context_aware_response(
            user_request=" ",
            provider_name="ollama",
            model_name="qwen2.5:1.5b",
        )

    reasoner.reason.assert_not_called()


def test_requires_reasoner(agent_dependencies):
    agent, _, _, _, _ = agent_dependencies
    agent.reasoner = None

    with pytest.raises(RuntimeError, match="No AI reasoning component"):
        agent.generate_context_aware_response(
            user_request="Explain MCP",
            provider_name="ollama",
            model_name="qwen2.5:1.5b",
        )


def test_requires_provider_name(agent_dependencies):
    agent, _, _, _, _ = agent_dependencies

    with pytest.raises(ValueError, match="Provider name cannot be empty"):
        agent.generate_context_aware_response(
            user_request="Explain MCP",
            provider_name=" ",
            model_name="qwen2.5:1.5b",
        )


def test_requires_model_name(agent_dependencies):
    agent, _, _, _, _ = agent_dependencies

    with pytest.raises(ValueError, match="Model name cannot be empty"):
        agent.generate_context_aware_response(
            user_request="Explain MCP",
            provider_name="ollama",
            model_name=" ",
        )


def test_returns_empty_sources_when_no_knowledge_found(agent_dependencies):
    agent, _, _, context_builder, _ = agent_dependencies

    context_builder.build.return_value = BuiltContext(
        context="",
        sources=[],
        chunk_count=0,
    )

    result = agent.generate_context_aware_response(
        user_request="Explain an unknown topic",
        provider_name="ollama",
        model_name="qwen2.5:1.5b",
    )

    assert result["sources"] == []
    assert result["chunk_count"] == 0
