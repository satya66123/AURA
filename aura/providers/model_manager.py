
import os

from dotenv import load_dotenv

from aura.providers.provider_factory import ProviderFactory


load_dotenv(override=True)


class ModelManager:
    """Manages model discovery and default model selection."""

    DEFAULT_MODEL_ENV = {
        "ollama": "OLLAMA_TRANSLATION_MODEL",
        "openai": "OPENAI_TRANSLATION_MODEL",
        "anthropic": "ANTHROPIC_TRANSLATION_MODEL",
        "gemini": "GEMINI_TRANSLATION_MODEL",
    }

    @staticmethod
    def get_models(provider_name: str) -> list[str]:
        provider = ProviderFactory.get_provider(
            provider_name.strip().lower()
        )
        models = provider.list_models()

        if not isinstance(models, list):
            raise TypeError("Provider must return a list of models.")

        return models

    @classmethod
    def validate_model(cls, provider_name: str, model_name: str) -> bool:
        if not model_name or not model_name.strip():
            raise ValueError("Model name cannot be empty")

        available_models = cls.get_models(provider_name)

        return model_name in available_models

    @classmethod
    def get_default_model(cls, provider_name: str) -> str | None:
        provider_name = provider_name.strip().lower()

        env_name = cls.DEFAULT_MODEL_ENV.get(provider_name)

        if env_name is None:
            raise ValueError(f"Unsupported provider: {provider_name}")

        available_models = cls.get_models(provider_name)

        if not available_models:
            return None

        configured_model = os.getenv(env_name)

        if configured_model and configured_model in available_models:
            return configured_model

        return available_models[0]

    @classmethod
    def get_model_selection(cls, provider_name: str):
        """Return available models and the configured default."""

        models = cls.get_models(provider_name)
        default_model = cls.get_default_model(provider_name)

        return {
            "models": models,
            "default_model": default_model,
            "default_index": (
                models.index(default_model)
                if default_model in models
                else None
            ),
        }
