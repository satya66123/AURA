
from unittest.mock import MagicMock

import pytest

from aura.ui import chat_page


@pytest.fixture
def mock_streamlit(monkeypatch):
    mock_st = MagicMock()

    monkeypatch.setattr(chat_page, "st", mock_st)

    monkeypatch.setattr(
        chat_page.ProviderFactory,
        "PROVIDERS",
        {
            "ollama": object(),
            "openai": object(),
            "anthropic": object(),
            "gemini": object()
        }
    )

    return mock_st


def test_provider_selection_displays_available_providers(
    mock_streamlit, monkeypatch
):
    monkeypatch.setattr(
        chat_page.ModelManager,
        "get_model_selection",
        lambda provider: {
            "models": ["qwen2.5:1.5b"],
            "default_model": "qwen2.5:1.5b",
            "default_index": 0
        }
    )

    mock_streamlit.selectbox.side_effect = [
        "ollama",
        "qwen2.5:1.5b"
    ]

    provider, model = chat_page.render_provider_model_selection()

    assert provider == "ollama"
    assert model == "qwen2.5:1.5b"


def test_model_selection_uses_configured_default(
    mock_streamlit, monkeypatch
):
    monkeypatch.setattr(
        chat_page.ModelManager,
        "get_model_selection",
        lambda provider: {
            "models": ["model-a", "model-b"],
            "default_model": "model-b",
            "default_index": 1
        }
    )

    mock_streamlit.selectbox.side_effect = [
        "ollama",
        "model-b"
    ]

    chat_page.render_provider_model_selection()

    model_call = mock_streamlit.selectbox.call_args_list[1]

    assert model_call.kwargs["index"] == 1


def test_model_selection_handles_empty_models(
    mock_streamlit, monkeypatch
):
    monkeypatch.setattr(
        chat_page.ModelManager,
        "get_model_selection",
        lambda provider: {
            "models": [],
            "default_model": None,
            "default_index": None
        }
    )

    mock_streamlit.selectbox.return_value = "ollama"

    provider, model = chat_page.render_provider_model_selection()

    assert provider == "ollama"
    assert model is None

    mock_streamlit.warning.assert_called_once()


def test_model_selection_handles_provider_error(
    mock_streamlit, monkeypatch
):
    def raise_error(provider):
        raise RuntimeError("Provider unavailable")

    monkeypatch.setattr(
        chat_page.ModelManager,
        "get_model_selection",
        raise_error
    )

    mock_streamlit.selectbox.return_value = "ollama"

    provider, model = chat_page.render_provider_model_selection()

    assert provider == "ollama"
    assert model is None

    mock_streamlit.error.assert_called_once_with(
        "Unable to retrieve models: Provider unavailable"
    )


def test_model_selection_handles_no_providers(
    mock_streamlit, monkeypatch
):
    monkeypatch.setattr(
        chat_page.ProviderFactory,
        "PROVIDERS",
        {}
    )

    provider, model = chat_page.render_provider_model_selection()

    assert provider is None
    assert model is None

    mock_streamlit.error.assert_called_once_with(
        "No AI providers are configured."
    )
