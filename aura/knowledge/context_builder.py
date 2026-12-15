
from dataclasses import dataclass
from typing import Any

from aura.knowledge.vector_search import SearchResult


@dataclass(frozen=True)
class ContextSource:
    """Source information for a context entry."""

    chunk_id: str
    document_id: str
    original_filename: str
    similarity: float


@dataclass(frozen=True)
class BuiltContext:
    """Structured context prepared for an LLM."""

    context: str
    sources: list[ContextSource]
    chunk_count: int


class ContextBuilder:
    """Build LLM-ready context from retrieved document chunks."""

    def __init__(self, max_context_length: int = 10000):
        if not isinstance(max_context_length, int) or isinstance(
            max_context_length, bool
        ):
            raise TypeError("Maximum context length must be an integer")

        if max_context_length <= 0:
            raise ValueError("Maximum context length must be greater than zero")

        self.max_context_length = max_context_length

    def build(
        self,
        results: list[SearchResult]
    ) -> BuiltContext:
        """Build context from search results within the length limit."""

        if not isinstance(results, list):
            raise TypeError("Results must be a list")

        context_parts = []
        sources = []
        current_length = 0

        for result in results:
            if not isinstance(result, SearchResult):
                raise TypeError("Every result must be a SearchResult")

            if not isinstance(result.text, str):
                raise ValueError("Result text must be a string")

            if not isinstance(result.metadata, dict):
                raise ValueError("Result metadata must be a dictionary")

            if not result.text.strip():
                continue

            document_id = result.metadata.get("document_id", "unknown")
            filename = result.metadata.get(
                "original_filename",
                "unknown"
            )

            if not isinstance(document_id, str):
                raise ValueError("Document ID must be a string")

            if not isinstance(filename, str):
                raise ValueError("Original filename must be a string")

            header = (
                f"[Source: {filename} | "
                f"Document ID: {document_id}]\n"
            )

            section = f"{header}{result.text.strip()}"
            separator = "\n\n" if context_parts else ""
            remaining = self.max_context_length - current_length - len(separator)

            if remaining <= 0:
                break

            if len(section) > remaining:
                # Do not include a partial source header.
                if remaining <= len(header):
                    break

                section = header + result.text.strip()[
                    :remaining - len(header)
                ]

            context_parts.append(section)
            current_length += len(separator) + len(section)

            sources.append(
                ContextSource(
                    chunk_id=result.chunk_id,
                    document_id=document_id,
                    original_filename=filename,
                    similarity=result.similarity
                )
            )

            if current_length >= self.max_context_length:
                break

        context = "\n\n".join(context_parts)

        return BuiltContext(
            context=context,
            sources=sources,
            chunk_count=len(sources)
        )
