
from unittest.mock import MagicMock, patch

import pytest

from aura.providers.llm_service import LLMService


def test_generate_response_returns_provider_response():
    service = LLMService()

    with patch(
        "aura.providers.llm_service.ProviderFactory.get_provider"
    ) as mock_factory:
        mock_provider = MagicMock()
        mock_provider.generate.return_value = "Hello from AURA!"
        mock_factory.return_value = mock_provider

        response = service.generate_response(
            "ollama",
            "qwen2.5:1.5b",
            "Hello"
        )

    assert response == "Hello from AURA!"


def test_generate_response_passes_prompt_and_model():
    service = LLMService()

    with patch(
        "aura.providers.llm_service.ProviderFactory.get_provider"
    ) as mock_factory:
        mock_provider = MagicMock()
        mock_provider.generate.return_value = "Response"
        mock_factory.return_value = mock_provider

        service.generate_response(
            "openai",
            "gpt-4o-mini",
            "Explain Python"
        )

        mock_provider.generate.assert_called_once_with(
            prompt="Explain Python",
            model="gpt-4o-mini"
        )


def test_empty_prompt_raises_value_error():
    service = LLMService()

    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        service.generate_response("ollama", "qwen2.5:1.5b", "")


def test_empty_model_raises_value_error():
    service = LLMService()

    with pytest.raises(ValueError, match="Model name cannot be empty"):
        service.generate_response("ollama", "", "Hello")


def test_non_string_response_raises_type_error():
    service = LLMService()

    with patch(
        "aura.providers.llm_service.ProviderFactory.get_provider"
    ) as mock_factory:
        mock_provider = MagicMock()
        mock_provider.generate.return_value = None
        mock_factory.return_value = mock_provider

        with pytest.raises(TypeError, match="Provider response must be a string"):
            service.generate_response(
                "ollama",
                "qwen2.5:1.5b",
                "Hello"
            )
