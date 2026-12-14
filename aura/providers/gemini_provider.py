
import os
import requests

from dotenv import load_dotenv

load_dotenv()

class GeminiProvider:
    """Basic provider for communicating with Google Gemini APIs."""

    def __init__(
        self,
        api_key=None,
        base_url="https://generativelanguage.googleapis.com/v1beta",
        timeout=120,
    ):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        if not self.api_key:
            raise ValueError(
                "Gemini API key is missing. "
                "Set GEMINI_API_KEY in your .env file."
            )

    def _headers(self):
        return {
            "x-goog-api-key": self.api_key,
            "Content-Type": "application/json",
        }

    def list_models(self):
        """Retrieve models supporting content generation."""
        response = requests.get(
            f"{self.base_url}/models",
            headers=self._headers(),
            timeout=self.timeout,
        )

        response.raise_for_status()

        available_models = []

        for model in response.json().get("models", []):
            supported_methods = model.get(
                "supportedGenerationMethods", []
            )

            if "generateContent" in supported_methods:
                model_name = model.get("name", "")

                if model_name.startswith("models/"):
                    model_name = model_name[len("models/"):]

                if model_name:
                    available_models.append(model_name)

        return available_models

    def generate(self, prompt, model=None, max_tokens=1024):
        """Generate a response using the Gemini generateContent API."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if model is None:
            model = os.getenv(
                "GEMINI_TRANSLATION_MODEL",
                "gemini-2.5-flash",
            )

        if not model or not model.strip():
            raise ValueError("Model cannot be empty.")

        if max_tokens <= 0:
            raise ValueError("max_tokens must be greater than zero.")

        model = model.removeprefix("models/")

        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ],
            "generationConfig": {
                "maxOutputTokens": max_tokens
            },
        }

        response = requests.post(
            f"{self.base_url}/models/{model}:generateContent",
            headers=self._headers(),
            json=payload,
            timeout=self.timeout,
        )

        response.raise_for_status()

        candidates = response.json().get("candidates", [])

        if not candidates:
            raise ValueError("Gemini returned no response candidates.")

        parts = candidates[0].get("content", {}).get("parts", [])

        return "".join(
            part.get("text", "")
            for part in parts
            if "text" in part
        )