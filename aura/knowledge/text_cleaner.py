import re
import unicodedata


class TextCleaner:
    """Clean and normalize extracted document text."""

    def clean(self, text: str) -> str:
        """Normalize text while preserving its meaning."""

        if not isinstance(text, str):
            raise TypeError("Input must be a string")

        # Normalize Unicode characters.
        text = unicodedata.normalize("NFKC", text)

        # Normalize line endings.
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # Remove null bytes and unwanted control characters.
        text = "".join(
            character
            for character in text
            if character in "\n\t" or not unicodedata.category(
                character
            ).startswith("C")
        )

        # Remove unnecessary spaces and tabs.
        text = re.sub(r"[^\S\n]+", " ", text)

        # Remove whitespace surrounding each line.
        lines = [
            line.strip()
            for line in text.split("\n")
        ]

        text = "\n".join(lines)

        # Limit excessive blank lines to one empty line.
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()