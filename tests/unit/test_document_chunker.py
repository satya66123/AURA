import pytest

from aura.knowledge.document_chunker import DocumentChunker


def test_chunk_short_document():
    chunker = DocumentChunker(chunk_size=10, chunk_overlap=2)

    chunks = chunker.chunk("Hello")

    assert len(chunks) == 1
    assert chunks[0].text == "Hello"


def test_chunk_long_document():
    chunker = DocumentChunker(chunk_size=10, chunk_overlap=2)

    chunks = chunker.chunk("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

    assert len(chunks) == 3
    assert chunks[0].text == "ABCDEFGHIJ"
    assert chunks[1].text == "IJKLMNOPQR"
    assert chunks[2].text == "QRSTUVWXYZ"


def test_chunk_indexes_are_sequential():
    chunker = DocumentChunker(chunk_size=5, chunk_overlap=1)

    chunks = chunker.chunk("ABCDEFGHIJK")

    assert [chunk.chunk_index for chunk in chunks] == [0, 1, 2]


def test_chunk_positions_are_correct():
    chunker = DocumentChunker(chunk_size=5, chunk_overlap=2)

    chunks = chunker.chunk("ABCDEFGHI")

    assert chunks[0].start_index == 0
    assert chunks[0].end_index == 5
    assert chunks[1].start_index == 3
    assert chunks[1].end_index == 8


def test_chunk_overlap_is_preserved():
    chunker = DocumentChunker(chunk_size=6, chunk_overlap=2)

    chunks = chunker.chunk("ABCDEFGHIJ")

    assert chunks[0].text[-2:] == chunks[1].text[:2]


def test_zero_overlap():
    chunker = DocumentChunker(chunk_size=4, chunk_overlap=0)

    chunks = chunker.chunk("ABCDEFGH")

    assert [chunk.text for chunk in chunks] == ["ABCD", "EFGH"]


def test_empty_document():
    chunker = DocumentChunker()

    assert chunker.chunk("") == []


def test_whitespace_only_document():
    chunker = DocumentChunker()

    assert chunker.chunk("   \n\t ") == []


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        DocumentChunker(chunk_size=0)


def test_negative_overlap():
    with pytest.raises(ValueError):
        DocumentChunker(chunk_size=10, chunk_overlap=-1)


def test_overlap_equal_to_chunk_size():
    with pytest.raises(ValueError):
        DocumentChunker(chunk_size=10, chunk_overlap=10)


def test_non_string_input():
    chunker = DocumentChunker()

    with pytest.raises(TypeError):
        chunker.chunk(123)


def test_all_chunks_reconstruct_original_without_gaps():
    text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    chunker = DocumentChunker(chunk_size=8, chunk_overlap=2)

    chunks = chunker.chunk(text)

    reconstructed = "".join(
        chunk.text if chunk.chunk_index == 0
        else chunk.text[chunker.chunk_overlap:]
        for chunk in chunks
    )

    assert reconstructed == text


def test_chunk_indexes_and_text_positions_match():
    text = "AURA KNOWLEDGE PROCESSING"
    chunker = DocumentChunker(chunk_size=8, chunk_overlap=2)

    chunks = chunker.chunk(text)

    for chunk in chunks:
        assert chunk.text == text[
            chunk.start_index:chunk.end_index
        ]