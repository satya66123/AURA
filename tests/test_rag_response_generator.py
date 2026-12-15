from unittest.mock import Mock

import pytest

from aura.knowledge.context_builder import BuiltContext
from aura.knowledge.rag_response_generator import (
    RAGResponse,
    RAGResponseGenerator,
)


@pytest.fixture
def llm_service():
    service = Mock()
    service.generate_response.return_value = "This is a generated answer."
    return service


@pytest.fixture
def generator(llm_service):
    return RAGResponseGenerator(llm_service=llm_service)


@pytest.fixture
def built_context():
    return BuiltContext(
        context="[Source: guide.txt | Document ID: doc-1]\nAURA is an AI assistant.",
        sources=[],
        chunk_count=1
    )


def test_generate_returns_rag_response(
    generator, built_context
):
    result = generator.generate(
        query="What is AURA?",
        built_context=built_context,
        provider_name="ollama",
        model_name="qwen2.5:1.5b"
    )

    assert isinstance(result, RAGResponse)
    assert result.query == "What is AURA?"
    assert result.answer == "This is a generated answer."


def test_generate_sends_context_to_llm(
    generator, llm_service, built_context
):
    generator.generate(
        query="What is AURA?",
        built_context=built_context,
        provider_name="ollama",
        model_name="qwen2.5:1.5b"
    )

    prompt = llm_service.generate_response.call_args.kwargs["prompt"]

    assert "AURA is an AI assistant." in prompt
    assert "What is AURA?" in prompt


def test_generate_uses_selected_provider_and_model(
    generator, llm_service, built_context
):
    generator.generate(
        query="What is AURA?",
        built_context=built_context,
        provider_name="ollama",
        model_name="qwen2.5:1.5b"
    )

    llm_service.generate_response.assert_called_once()

    arguments = llm_service.generate_response.call_args.kwargs

    assert arguments["provider_name"] == "ollama"
    assert arguments["model_name"] == "qwen2.5:1.5b"


def test_generate_handles_empty_context(
    generator, llm_service
):
    empty_context = BuiltContext(
        context="",
        sources=[],
        chunk_count=0
    )

    generator.generate(
        query="What is AURA?",
        built_context=empty_context,
        provider_name="ollama",
        model_name="qwen2.5:1.5b"
    )

    prompt = llm_service.generate_response.call_args.kwargs["prompt"]

    assert "No relevant knowledge context was found" in prompt


def test_generate_rejects_empty_query(
    generator, built_context
):
    with pytest.raises(ValueError, match="Query cannot be empty"):
        generator.generate(
            query=" ",
            built_context=built_context,
            provider_name="ollama",
            model_name="qwen2.5:1.5b"
        )


def test_generate_rejects_invalid_context(generator):
    with pytest.raises(TypeError, match="BuiltContext"):
        generator.generate(
            query="What is AURA?",
            built_context="invalid",
            provider_name="ollama",
            model_name="qwen2.5:1.5b"
        )


def test_generate_rejects_empty_provider(
    generator, built_context
):
    with pytest.raises(ValueError, match="Provider name"):
        generator.generate(
            query="What is AURA?",
            built_context=built_context,
            provider_name=" ",
            model_name="qwen2.5:1.5b"
        )


def test_generate_rejects_empty_model(
    generator, built_context
):
    with pytest.raises(ValueError, match="Model name"):
        generator.generate(
            query="What is AURA?",
            built_context=built_context,
            provider_name="ollama",
            model_name=" "
        )


def test_generate_propagates_llm_errors(
    llm_service, built_context
):
    llm_service.generate_response.side_effect = RuntimeError(
        "Provider failed"
    )

    generator = RAGResponseGenerator(llm_service=llm_service)

    with pytest.raises(RuntimeError, match="Provider failed"):
        generator.generate(
            query="What is AURA?",
            built_context=built_context,
            provider_name="ollama",
            model_name="qwen2.5:1.5b"
        )