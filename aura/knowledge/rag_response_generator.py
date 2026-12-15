from dataclasses import dataclass

from aura.knowledge.context_builder import BuiltContext
from aura.providers.llm_service import LLMService


@dataclass(frozen=True)
class RAGResponse:
    """Generated response based on retrieved knowledge."""

    query: str
    answer: str


class RAGResponseGenerator:
    """Generate answers using retrieved context and an LLM."""

    def __init__(self, llm_service: LLMService | None = None):
        self.llm_service = llm_service or LLMService()

    def generate(
        self,
        query: str,
        built_context: BuiltContext,
        provider_name: str,
        model_name: str
    ) -> RAGResponse:
        """Generate an answer using the supplied knowledge context."""

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty.")

        if not isinstance(built_context, BuiltContext):
            raise TypeError("Built context must be a BuiltContext object.")

        if not isinstance(provider_name, str) or not provider_name.strip():
            raise ValueError("Provider name cannot be empty.")

        if not isinstance(model_name, str) or not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        if not built_context.context.strip():
            prompt = (
                "You are AURA, an AI assistant.\n\n"
                "No relevant knowledge context was found for the question.\n"
                "Clearly explain that the available knowledge does not "
                "contain enough information to answer.\n"
                "Do not invent facts or use unsupported information.\n\n"
                f"Question: {query.strip()}"
            )
        else:
            prompt = (
                "You are AURA, an AI assistant that answers questions "
                "using the supplied knowledge context.\n\n"
                "Instructions:\n"
                "1. Answer using the provided context.\n"
                "2. Do not invent facts or unsupported details.\n"
                "3. If the context does not contain enough information, "
                "clearly say so.\n"
                "4. Give a clear and relevant answer.\n\n"
                f"Knowledge Context:\n{built_context.context}\n\n"
                f"Question:\n{query.strip()}\n\n"
                "Answer:"
            )

        answer = self.llm_service.generate_response(
            provider_name=provider_name,
            model_name=model_name,
            prompt=prompt
        )

        if not isinstance(answer, str):
            raise TypeError("Generated answer must be a string.")

        return RAGResponse(
            query=query.strip(),
            answer=answer
        )