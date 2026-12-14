
from dotenv import load_dotenv
import os

from aura.providers.openai_provider import OpenAIProvider

load_dotenv(override=True)

print("API key loaded:", bool(os.getenv("OPENAI_API_KEY")))
print("Configured model:", os.getenv("OPENAI_TRANSLATION_MODEL"))

try:
    provider = OpenAIProvider()

    models = provider.list_models()
    print("Model discovery successful:", len(models), "models found")

    model = os.getenv("OPENAI_TRANSLATION_MODEL", "gpt-4o-mini")

    if model not in models:
        raise ValueError(f"Model {model} is not available.")

    response = provider.generate(
        prompt="Reply with exactly: AURA works",
        model=model,
    )

    print("Generation successful!")
    print("Response:", response)

except Exception as error:
    print("OpenAI connection failed.")
    print("Error type:", type(error).__name__)
    print("Error details:", str(error))
