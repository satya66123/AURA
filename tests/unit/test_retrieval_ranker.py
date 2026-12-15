
import pytest

from aura.knowledge.retrieval_ranker import RetrievalRanker
from aura.knowledge.vector_search import SearchResult


@pytest.fixture
def ranker():
    return RetrievalRanker()


@pytest.fixture
def results():
    return [
        SearchResult("chunk-1", "Python basics", {}, 0.6, 0.4),
        SearchResult("chunk-2", "MCP architecture", {}, 0.2, 0.8),
        SearchResult("chunk-3", "AURA assistant", {}, 0.4, 0.6),
    ]


def test_rank_by_similarity_descending(ranker, results):
    ranked = ranker.rank(results)

    assert [item.chunk_id for item in ranked] == [
        "chunk-2", "chunk-3", "chunk-1"
    ]


def test_rank_highest_similarity_first(ranker, results):
    ranked = ranker.rank(results)

    assert ranked[0].similarity == 0.8


def test_rank_empty_results(ranker):
    assert ranker.rank([]) == []


def test_rank_single_result(ranker, results):
    ranked = ranker.rank(results[:1])

    assert len(ranked) == 1
    assert ranked[0].chunk_id == "chunk-1"


def test_rank_with_top_k(ranker, results):
    ranked = ranker.rank(results, top_k=2)

    assert len(ranked) == 2
    assert ranked[0].chunk_id == "chunk-2"


def test_rank_top_k_larger_than_results(ranker, results):
    ranked = ranker.rank(results, top_k=10)

    assert len(ranked) == 3


def test_rank_with_minimum_similarity(ranker, results):
    ranked = ranker.rank(results, min_similarity=0.6)

    assert len(ranked) == 2
    assert all(item.similarity >= 0.6 for item in ranked)


def test_rank_with_top_k_and_threshold(ranker, results):
    ranked = ranker.rank(
        results,
        top_k=1,
        min_similarity=0.5
    )

    assert len(ranked) == 1
    assert ranked[0].chunk_id == "chunk-2"


def test_rank_threshold_excludes_all_results(ranker, results):
    ranked = ranker.rank(results, min_similarity=0.9)

    assert ranked == []


def test_rank_rejects_non_list_results(ranker):
    with pytest.raises(TypeError, match="Results must be a list"):
        ranker.rank("invalid")


def test_rank_rejects_invalid_result_type(ranker):
    with pytest.raises(TypeError, match="SearchResult"):
        ranker.rank(["invalid"])


def test_rank_rejects_invalid_top_k(ranker, results):
    with pytest.raises(ValueError, match="greater than zero"):
        ranker.rank(results, top_k=0)


def test_rank_rejects_non_integer_top_k(ranker, results):
    with pytest.raises(TypeError, match="top_k"):
        ranker.rank(results, top_k=1.5)


def test_rank_rejects_boolean_top_k(ranker, results):
    with pytest.raises(TypeError, match="top_k"):
        ranker.rank(results, top_k=True)


def test_rank_rejects_invalid_similarity_threshold(ranker, results):
    with pytest.raises(ValueError, match="between 0 and 1"):
        ranker.rank(results, min_similarity=1.5)


def test_rank_rejects_non_numeric_threshold(ranker, results):
    with pytest.raises(TypeError, match="numeric"):
        ranker.rank(results, min_similarity="high")


def test_rank_rejects_invalid_result_similarity(ranker):
    invalid_result = SearchResult(
        "chunk-invalid", "Invalid score", {}, 0.1, 1.5
    )

    with pytest.raises(ValueError, match="between 0 and 1"):
        ranker.rank([invalid_result])


def test_rank_preserves_equal_score_order(ranker):
    first = SearchResult("chunk-1", "First", {}, 0.3, 0.7)
    second = SearchResult("chunk-2", "Second", {}, 0.3, 0.7)

    ranked = ranker.rank([first, second])

    assert [item.chunk_id for item in ranked] == [
        "chunk-1", "chunk-2"
    ]


def test_rank_does_not_modify_original_results(ranker, results):
    original_order = [item.chunk_id for item in results]

    ranker.rank(results)

    assert [item.chunk_id for item in results] == original_order
