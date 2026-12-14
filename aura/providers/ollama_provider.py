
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
        """Retrieve available local Ollama models."""

        response = requests.get(
            f"{self.host}/api/tags",
            timeout=self.timeout
        )
        response.raise_for_status()

        data = response.json()

        return [
            model["name"]
            for model in data.get("models", [])
        ]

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
