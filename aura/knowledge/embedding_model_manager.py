
import requests

from aura.config.settings import settings
from aura.knowledge.embedding_generator import EmbeddingGenerator


class EmbeddingModelManager:
    """Manage Ollama embedding model configuration and availability."""

    def __init__(
        self,
        model: str = settings.embedding_model,
        base_url: str = settings.ollama_base_url,
        timeout: int = settings.embedding_timeout
    ):
        if not model or not model.strip():
            raise ValueError("Embedding model must not be empty")

        if not base_url or not base_url.strip():
            raise ValueError("Ollama base URL must not be empty")

        if timeout <= 0:
            raise ValueError("Timeout must be greater than zero")

        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def list_available_models(self) -> list[str]:
        """Return models currently installed in Ollama."""

        response = requests.get(
            f"{self.base_url}/api/tags",
            timeout=self.timeout
        )
        response.raise_for_status()

        data = response.json()
        models = data.get("models", [])

        if not isinstance(models, list):
            raise ValueError("Invalid Ollama model response")

        return [
            item["name"]
            for item in models
            if isinstance(item, dict)
            and isinstance(item.get("name"), str)
        ]

    def is_model_available(self, model: str) -> bool:
        """Check whether a model is installed in Ollama."""

        if not model or not model.strip():
            raise ValueError("Embedding model must not be empty")

        return model in self.list_available_models()

    def validate_model(self, model: str) -> bool:
        """Validate that the selected embedding model is installed."""

        if not self.is_model_available(model):
            raise ValueError(
                f"Embedding model '{model}' is not installed in Ollama"
            )

        return True

    def get_default_model(self) -> str:
        """Return the configured default embedding model."""

        return self.model

    def create_generator(self, model: str | None = None) -> EmbeddingGenerator:
        """Create an embedding generator using the selected model."""

        selected_model = model or self.model
        self.validate_model(selected_model)

        return EmbeddingGenerator(
            model=selected_model,
            base_url=self.base_url,
            timeout=self.timeout
        )
