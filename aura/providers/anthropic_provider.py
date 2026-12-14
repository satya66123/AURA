
import os
import requests

from dotenv import load_dotenv

load_dotenv()


class AnthropicProvider:
    """Basic provider for communicating with Anthropic APIs."""

    def __init__(
        self,
        api_key=None,
        base_url="https://api.anthropic.com/v1",
        timeout=120,
    ):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        if not self.api_key:
            raise ValueError(
                "Anthropic API key is missing. "
                "Set ANTHROPIC_API_KEY in your .env file."
            )

    def _headers(self):
        return {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

    def list_models(self):
        """Retrieve models available to the authenticated account."""
        response = requests.get(
            f"{self.base_url}/models",
            headers=self._headers(),
            timeout=self.timeout,
        )

        response.raise_for_status()

        return [
            model["id"]
            for model in response.json().get("data", [])
        ]

    def generate(self, prompt, model=None, max_tokens=1024):
        """Generate a response using the Anthropic Messages API."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if model is None:
            model = os.getenv(
                "ANTHROPIC_TRANSLATION_MODEL",
                "claude-sonnet-4-5",
            )

        if not model or not model.strip():
            raise ValueError("Model cannot be empty.")

        if max_tokens <= 0:
            raise ValueError("max_tokens must be greater than zero.")

        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        }

        response = requests.post(
            f"{self.base_url}/messages",
            headers=self._headers(),
            json=payload,
            timeout=self.timeout,
        )

        response.raise_for_status()

        content = response.json().get("content", [])

        return "".join(
            block.get("text", "")
            for block in content
            if block.get("type") == "text"
        )
