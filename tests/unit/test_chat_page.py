
from unittest.mock import MagicMock

import pytest

from aura.ui import chat_page


class MockSessionState(dict):
    """Dictionary supporting Streamlit-style attribute access."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(name) from None

    def __setattr__(self, name, value):
        self[name] = value


@pytest.fixture
def mock_streamlit(monkeypatch):
    """Provide a lightweight mock Streamlit interface."""

    mock_st = MagicMock()
    mock_st.session_state = MockSessionState()

    mock_st.chat_message.return_value.__enter__ = MagicMock()
    mock_st.chat_message.return_value.__exit__ = MagicMock(
        return_value=False
    )

    mock_st.spinner.return_value.__enter__ = MagicMock()
    mock_st.spinner.return_value.__exit__ = MagicMock(
        return_value=False
    )

    monkeypatch.setattr(chat_page, "st", mock_st)

    monkeypatch.setattr(
        chat_page.ProviderFactory,
        "PROVIDERS",
        {
            "ollama": object(),
            "openai": object()
        }
    )

    monkeypatch.setattr(
        chat_page.ModelManager,
        "get_models",
        lambda provider: (
            ["qwen2.5:1.5b", "gpt-4o-mini"]
        )
    )

    monkeypatch.setattr(
        chat_page.ModelManager,
        "get_default_model",
        lambda provider: (
            "qwen2.5:1.5b"
            if provider == "ollama"
            else "gpt-4o-mini"
        )
    )

    return mock_st


def test_initialize_chat_creates_message_history(
    mock_streamlit
):
    chat_page.initialize_chat()

    assert mock_streamlit.session_state["chat_messages"] == []


def test_initialize_chat_preserves_existing_history(
    mock_streamlit
):
    existing = [
        {
            "role": "user",
            "content": "Hello"
        }
    ]

    mock_streamlit.session_state["chat_messages"] = existing

    chat_page.initialize_chat()

    assert (
        mock_streamlit.session_state["chat_messages"]
        == existing
    )


def test_render_chat_page_displays_aura_title(
    mock_streamlit
):
    mock_streamlit.selectbox.side_effect = [
        "ollama",
        "qwen2.5:1.5b"
    ]

    mock_streamlit.chat_input.return_value = None

    chat_page.render_chat_page()

    mock_streamlit.title.assert_called_once_with("🤖 AURA")
    mock_streamlit.subheader.assert_called_once()


def test_render_chat_page_displays_provider_and_model(
    mock_streamlit
):
    mock_streamlit.selectbox.side_effect = [
        "ollama",
        "qwen2.5:1.5b"
    ]

    mock_streamlit.chat_input.return_value = None

    chat_page.render_chat_page()

    assert mock_streamlit.selectbox.call_count == 2


def test_render_chat_page_sends_prompt_to_llm(
    mock_streamlit,
    monkeypatch
):
    mock_streamlit.selectbox.side_effect = [
        "ollama",
        "qwen2.5:1.5b"
    ]

    mock_streamlit.chat_input.return_value = "Explain Python"

    mock_service = MagicMock()
    mock_service.generate_response.return_value = (
        "Python is a language."
    )

    monkeypatch.setattr(
        chat_page,
        "LLMService",
        lambda: mock_service
    )

    chat_page.render_chat_page()

    mock_service.generate_response.assert_called_once_with(
        provider_name="ollama",
        model_name="qwen2.5:1.5b",
        prompt="Explain Python"
    )

    messages = mock_streamlit.session_state["chat_messages"]

    assert messages == [
        {
            "role": "user",
            "content": "Explain Python"
        },
        {
            "role": "assistant",
            "content": "Python is a language."
        }
    ]


def test_render_chat_page_handles_llm_error(
    mock_streamlit,
    monkeypatch
):
    mock_streamlit.selectbox.side_effect = [
        "ollama",
        "qwen2.5:1.5b"
    ]

    mock_streamlit.chat_input.return_value = "Hello"

    mock_service = MagicMock()
    mock_service.generate_response.side_effect = RuntimeError(
        "Provider unavailable"
    )

    monkeypatch.setattr(
        chat_page,
        "LLMService",
        lambda: mock_service
    )

    chat_page.render_chat_page()

    mock_streamlit.error.assert_called_once_with(
        "Response generation failed: Provider unavailable"
    )
