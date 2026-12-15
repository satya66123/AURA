import pytest

from aura.knowledge.text_cleaner import TextCleaner


def test_clean_normal_text():
    cleaner = TextCleaner()

    assert cleaner.clean("Hello AURA") == "Hello AURA"


def test_remove_leading_and_trailing_whitespace():
    cleaner = TextCleaner()

    assert cleaner.clean("  Hello AURA  ") == "Hello AURA"


def test_normalize_multiple_spaces():
    cleaner = TextCleaner()

    assert cleaner.clean("Hello     AURA") == "Hello AURA"


def test_normalize_tabs():
    cleaner = TextCleaner()

    assert cleaner.clean("Hello\t\tAURA") == "Hello AURA"


def test_preserve_paragraphs():
    cleaner = TextCleaner()

    text = "First paragraph.\n\nSecond paragraph."

    assert cleaner.clean(text) == text


def test_remove_excessive_blank_lines():
    cleaner = TextCleaner()

    text = "First paragraph.\n\n\n\nSecond paragraph."

    assert cleaner.clean(text) == (
        "First paragraph.\n\nSecond paragraph."
    )


def test_normalize_line_endings():
    cleaner = TextCleaner()

    assert cleaner.clean("Hello\r\nAURA") == "Hello\nAURA"


def test_remove_null_bytes():
    cleaner = TextCleaner()

    assert cleaner.clean("Hello\x00 AURA") == "Hello AURA"


def test_empty_text():
    cleaner = TextCleaner()

    assert cleaner.clean("") == ""


def test_non_string_input_rejected():
    cleaner = TextCleaner()

    with pytest.raises(TypeError):
        cleaner.clean(123)


def test_preserve_punctuation():
    cleaner = TextCleaner()

    text = "AURA: AI, MCP, RAG & Knowledge Integration!"

    assert cleaner.clean(text) == text


def test_unicode_normalization():
    cleaner = TextCleaner()

    assert cleaner.clean("ＡＵＲＡ") == "AURA"