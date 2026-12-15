
from aura.knowledge.vector_search import SearchResult


class RetrievalRanker:
    """Rank vector search results by relevance."""

    def rank(
        self,
        results: list[SearchResult],
        top_k: int | None = None,
        min_similarity: float | None = None
    ) -> list[SearchResult]:
        """Return search results ordered by highest similarity."""

        if not isinstance(results, list):
            raise TypeError("Results must be a list")

        if top_k is not None:
            if not isinstance(top_k, int) or isinstance(top_k, bool):
                raise TypeError("top_k must be an integer")

            if top_k <= 0:
                raise ValueError("top_k must be greater than zero")

        if min_similarity is not None:
            if isinstance(min_similarity, bool) or not isinstance(
                min_similarity, (int, float)
            ):
                raise TypeError("Minimum similarity must be numeric")

            if not 0 <= min_similarity <= 1:
                raise ValueError(
                    "Minimum similarity must be between 0 and 1"
                )

        for result in results:
            if not isinstance(result, SearchResult):
                raise TypeError("Every result must be a SearchResult")

            if not isinstance(result.similarity, (int, float)):
                raise ValueError("Similarity score must be numeric")

            if not 0 <= result.similarity <= 1:
                raise ValueError(
                    "Similarity score must be between 0 and 1"
                )

        ranked_results = sorted(
            results,
            key=lambda result: result.similarity,
            reverse=True
        )

        if min_similarity is not None:
            ranked_results = [
                result
                for result in ranked_results
                if result.similarity >= min_similarity
            ]

        if top_k is not None:
            ranked_results = ranked_results[:top_k]

        return ranked_results
