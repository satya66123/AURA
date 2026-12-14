
import pytest
from unittest.mock import Mock

from aura.providers.ollama_provider import OllamaProvider


def test_provider_initialization():
    provider = OllamaProvider()

    assert provider.host == "http://localhost:11434"


def test_custom_host():
    provider = OllamaProvider(
        host="http://127.0.0.1:11434/"
    )

    assert provider.host == "http://127.0.0.1:11434"


def test_list_models(monkeypatch):
    mock_response = Mock()

    mock_response.json.return_value = {
        "models": [
            {"name": "qwen2.5:1.5b"},
            {"name": "gemma2:2b"}
        ]
    }

    mock_response.raise_for_status.return_value = None

    monkeypatch.setattr(
        "aura.providers.ollama_provider.requests.get",
        lambda *args, **kwargs: mock_response
    )

    provider = OllamaProvider()

    models = provider.list_models()

    assert models == ["qwen2.5:1.5b", "gemma2:2b"]


def test_generate_response(monkeypatch):
    mock_response = Mock()

    mock_response.json.return_value = {
        "message": {
            "content": "Hello from Ollama!"
        }
    }

    mock_response.raise_for_status.return_value = None

    monkeypatch.setattr(
        "aura.providers.ollama_provider.requests.post",
        lambda *args, **kwargs: mock_response
    )

    provider = OllamaProvider()

    result = provider.generate(
        prompt="Hello",
        model="qwen2.5:1.5b"
    )

    assert result == "Hello from Ollama!"


def test_empty_prompt_rejected():
    provider = OllamaProvider()

    with pytest.raises(ValueError):
        provider.generate("", "qwen2.5:1.5b")


def test_empty_model_rejected():
    provider = OllamaProvider()

    with pytest.raises(ValueError):
        provider.generate("Hello", "")
