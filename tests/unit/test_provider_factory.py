
import pytest

from aura.providers.provider_factory import ProviderFactory
from aura.providers.ollama_provider import OllamaProvider
from aura.providers.openai_provider import OpenAIProvider
from aura.providers.anthropic_provider import AnthropicProvider
from aura.providers.gemini_provider import GeminiProvider


@pytest.mark.parametrize(
    "provider_name, expected_class",
    [
        ("ollama", OllamaProvider),
        ("openai", OpenAIProvider),
        ("anthropic", AnthropicProvider),
        ("gemini", GeminiProvider),
    ],
)
def test_get_provider_returns_correct_provider(
    provider_name, expected_class
):
    provider = ProviderFactory.get_provider(provider_name)

    assert isinstance(provider, expected_class)


def test_provider_selection_is_case_insensitive():
    provider = ProviderFactory.get_provider("OPENAI")

    assert isinstance(provider, OpenAIProvider)


def test_provider_selection_accepts_surrounding_spaces():
    provider = ProviderFactory.get_provider(" ollama ")

    assert isinstance(provider, OllamaProvider)


def test_unsupported_provider_raises_value_error():
    with pytest.raises(ValueError, match="Unsupported provider"):
        ProviderFactory.get_provider("unknown")


def test_empty_provider_name_raises_value_error():
    with pytest.raises(ValueError, match="Unsupported provider"):
        ProviderFactory.get_provider("")
