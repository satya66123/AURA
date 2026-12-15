from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentChunk:
    """A section of text extracted from a document."""

    chunk_index: int
    text: str
    start_index: int
    end_index: int


class DocumentChunker:
    """Split document text into overlapping chunks."""

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ):
        if chunk_size <= 0:
            raise ValueError("Chunk size must be greater than zero")

        if chunk_overlap < 0:
            raise ValueError("Chunk overlap cannot be negative")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "Chunk overlap must be smaller than chunk size"
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(self, text: str) -> list[DocumentChunk]:
        """Split text into ordered, overlapping chunks."""

        if not isinstance(text, str):
            raise TypeError("Input must be a string")

        if not text.strip():
            return []

        chunks = []
        start = 0
        chunk_index = 0

        while start < len(text):
            end = min(start + self.chunk_size, len(text))

            chunks.append(
                DocumentChunk(
                    chunk_index=chunk_index,
                    text=text[start:end],
                    start_index=start,
                    end_index=end
                )
            )

            if end == len(text):
                break

            start = end - self.chunk_overlap
            chunk_index += 1

        return chunks