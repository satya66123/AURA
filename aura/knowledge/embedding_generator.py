from typing import Optional

import requests


class EmbeddingGenerator:
    """Generate text embeddings using Ollama."""

    DEFAULT_MODEL = "nomic-embed-text:latest"
    DEFAULT_BASE_URL = "http://localhost:11434"

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = 60
    ):
        if not model or not model.strip():
            raise ValueError("Embedding model must not be empty")

        if timeout <= 0:
            raise ValueError("Timeout must be greater than zero")

        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def generate_embedding(self, text: str) -> list[float]:
        """Generate an embedding for a single text."""

        if not isinstance(text, str):
            raise TypeError("Input must be a string")

        if not text.strip():
            raise ValueError("Input text must not be empty")

        response = requests.post(
            f"{self.base_url}/api/embed",
            json={
                "model": self.model,
                "input": text
            },
            timeout=self.timeout
        )

        response.raise_for_status()

        data = response.json()
        embeddings = data.get("embeddings")

        if not embeddings or not embeddings[0]:
            raise ValueError("Ollama returned an empty embedding")

        return embeddings[0]

    def generate_embeddings(
        self,
        texts: list[str]
    ) -> list[list[float]]:
        """Generate embeddings for multiple texts."""

        if not isinstance(texts, list):
            raise TypeError("Input must be a list of strings")

        if not texts:
            return []

        if any(not isinstance(text, str) for text in texts):
            raise TypeError("All inputs must be strings")

        if any(not text.strip() for text in texts):
            raise ValueError("Input texts must not contain empty strings")

        response = requests.post(
            f"{self.base_url}/api/embed",
            json={
                "model": self.model,
                "input": texts
            },
            timeout=self.timeout
        )

        response.raise_for_status()

        data = response.json()
        embeddings = data.get("embeddings")

        if not isinstance(embeddings, list) or len(embeddings) != len(texts):
            raise ValueError("Invalid embedding response")

        if any(not isinstance(vector, list) or not vector for vector in embeddings):
            raise ValueError("Ollama returned an invalid embedding vector")

        return embeddings