
from dataclasses import dataclass

from aura.knowledge.text_cleaner import TextCleaner
from aura.knowledge.vector_search import SearchResult, VectorSearch


@dataclass(frozen=True)
class ProcessedQuery:
    """Contains a cleaned query and its retrieved document chunks."""

    original_query: str
    cleaned_query: str
    results: list[SearchResult]


class QueryProcessor:
    """Validate, clean and retrieve information for user queries."""

    def __init__(
        self,
        vector_search: VectorSearch,
        text_cleaner: TextCleaner | None = None
    ):
        if vector_search is None:
            raise ValueError("Vector search must not be None")

        self.vector_search = vector_search
        self.text_cleaner = text_cleaner or TextCleaner()

    def process(
        self,
        query: str,
        top_k: int = 5
    ) -> ProcessedQuery:
        """Clean a query and retrieve relevant document chunks."""

        if not isinstance(query, str):
            raise TypeError("Query must be a string")

        if not query.strip():
            raise ValueError("Query must not be empty")

        if not isinstance(top_k, int) or isinstance(top_k, bool):
            raise TypeError("top_k must be an integer")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        cleaned_query = self.text_cleaner.clean(query)

        if not cleaned_query:
            raise ValueError("Query is empty after cleaning")

        results = self.vector_search.search(
            cleaned_query,
            top_k=top_k
        )

        return ProcessedQuery(
            original_query=query,
            cleaned_query=cleaned_query,
            results=results
        )
