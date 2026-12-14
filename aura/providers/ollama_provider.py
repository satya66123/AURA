
import requests


class OllamaProvider:
    """Basic client for communicating with Ollama."""

    def __init__(
        self,
        host: str = "http://localhost:11434",
        timeout: int = 120
    ):
        self.host = host.rstrip("/")
        self.timeout = timeout

    def list_models(self) -> list[str]:
        """Return unique local generative models, excluding cloud and embedding models."""

        response = requests.get(
            f"{self.host}/api/tags",
            timeout=self.timeout
        )
        response.raise_for_status()

        data = response.json()

        excluded_keywords = (
            "cloud",
            "embed",
            "embedding",
        )

        unique_models = {}

        for model in data.get("models", []):
            model_name = model.get("name", "")
            model_digest = model.get("digest")

            if not model_name:
                continue

            normalized_name = model_name.lower()

            if any(keyword in normalized_name for keyword in excluded_keywords):
                continue

            # Keep only one name for models sharing the same digest.
            identity = model_digest or normalized_name

            if identity not in unique_models:
                unique_models[identity] = model_name

        return list(unique_models.values())

    def generate(
        self,
        prompt: str,
        model: str
    ) -> str:
        """Send a prompt to an Ollama model."""

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        if not model.strip():
            raise ValueError("Model name cannot be empty")

        response = requests.post(
            f"{self.host}/api/chat",
            json={
                "model": model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False
            },
            timeout=self.timeout
        )

        response.raise_for_status()

        data = response.json()

        return data["message"]["content"]
