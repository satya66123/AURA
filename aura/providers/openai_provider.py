
import os
import requests

from dotenv import load_dotenv

# Load environment variables from the project-root .env file.
load_dotenv()


class OpenAIProvider:
    """Basic provider for communicating with OpenAI APIs."""

    def __init__(
        self,
        api_key=None,
        base_url="https://api.openai.com/v1",
        timeout=120,
    ):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        if not self.api_key:
            raise ValueError(
                "OpenAI API key is missing. "
                "Set OPENAI_API_KEY in your .env file."
            )

    def _headers(self):
        """Return authentication headers."""
        return {
            "Authorization": f"Bearer {self.api_key}",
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

    def generate(self, prompt, model=None):
        """Generate a response using the selected OpenAI model."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if model is None:
            model = os.getenv(
                "OPENAI_TRANSLATION_MODEL",
                "gpt-4o-mini",
            )

        if not model or not model.strip():
            raise ValueError("Model cannot be empty.")

        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        }

        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=self._headers(),
            json=payload,
            timeout=self.timeout,
        )

        if response.status_code != 200:
            print("OpenAI HTTP Status:", response.status_code)
            print("OpenAI Error Details:", response.text)

        response.raise_for_status()

        return response.json()["choices"][0]["message"]["content"]
