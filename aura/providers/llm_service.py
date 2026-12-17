
from aura.providers.provider_factory import ProviderFactory


class LLMService:
    """Handles prompt submission and response generation."""

    @staticmethod
    def generate_response(
            provider_name: str,
            model_name: str,
            prompt: str
    ) -> str:
        """Generate a response using the selected provider and model."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if not model_name or not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        provider = ProviderFactory.get_provider(provider_name)

        response = provider.generate(
            prompt=prompt,
            model=model_name
        )

        if not isinstance(response, str):
            raise TypeError("Provider response must be a string.")

        return response
