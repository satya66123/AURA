from dataclasses import dataclass

from aura.knowledge.context_builder import BuiltContext, ContextSource
from aura.knowledge.rag_response_generator import RAGResponse


@dataclass(frozen=True)
class AttributedSource:
    """A numbered source supporting a RAG response."""

    source_number: int
    chunk_id: str
    document_id: str
    original_filename: str
    similarity: float


@dataclass(frozen=True)
class AttributedResponse:
    """A RAG response with its supporting sources."""

    query: str
    answer: str
    sources: list[AttributedSource]


class SourceAttributor:
    """Attach retrieved document sources to a generated RAG response."""

    def attribute(
        self,
        response: RAGResponse,
        built_context: BuiltContext
    ) -> AttributedResponse:

        if not isinstance(response, RAGResponse):
            raise TypeError("Response must be a RAGResponse object.")

        if not isinstance(built_context, BuiltContext):
            raise TypeError("Context must be a BuiltContext object.")

        attributed_sources = []

        for index, source in enumerate(built_context.sources, start=1):
            if not isinstance(source, ContextSource):
                raise TypeError(
                    "Every source must be a ContextSource object."
                )

            attributed_sources.append(
                AttributedSource(
                    source_number=index,
                    chunk_id=source.chunk_id,
                    document_id=source.document_id,
                    original_filename=source.original_filename,
                    similarity=source.similarity
                )
            )

        return AttributedResponse(
            query=response.query,
            answer=response.answer,
            sources=attributed_sources
        )