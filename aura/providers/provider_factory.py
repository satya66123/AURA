
from aura.providers.ollama_provider import OllamaProvider
from aura.providers.openai_provider import OpenAIProvider
from aura.providers.anthropic_provider import AnthropicProvider
from aura.providers.gemini_provider import GeminiProvider


class ProviderFactory:
    """Creates an AI provider based on the selected provider name."""

    PROVIDERS = {
        "ollama": OllamaProvider,
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "gemini": GeminiProvider,
    }

    @classmethod
    def get_provider(cls, provider_name: str):
        """Return an instance of the requested AI provider."""

        normalized_name = provider_name.strip().lower()
        provider_class = cls.PROVIDERS.get(normalized_name)

        if provider_class is None:
            supported = ", ".join(cls.PROVIDERS.keys())
            raise ValueError(
                f"Unsupported provider: {provider_name}. "
                f"Supported providers: {supported}"
            )

        return provider_class()
