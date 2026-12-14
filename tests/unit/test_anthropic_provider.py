
import pytest
from unittest.mock import Mock, patch

from aura.providers.anthropic_provider import AnthropicProvider

def test_provider_initialization():
    provider = AnthropicProvider(api_key="test-key")

    assert provider.api_key == "test-key"
    assert provider.base_url == "https://api.anthropic.com/v1"
    assert provider.timeout == 120

def test_custom_base_url():
    provider = AnthropicProvider(
        api_key="test-key",
        base_url="https://example.com/v1/",
    )

    assert provider.base_url == "https://example.com/v1"

def test_missing_api_key():
    with patch.dict("os.environ", {}, clear=True):
        with pytest.raises(ValueError):
            AnthropicProvider()

@patch("aura.providers.anthropic_provider.requests.get")
def test_list_models(mock_get):
    mock_response = Mock()

    mock_response.json.return_value = {
        "data": [
            {"id": "claude-sonnet-4-5"},
            {"id": "claude-haiku-4-5"},
        ]
    }

    mock_get.return_value = mock_response

    provider = AnthropicProvider(api_key="test-key")
    models = provider.list_models()

    assert models == [
        "claude-sonnet-4-5",
        "claude-haiku-4-5",
    ]

    mock_response.raise_for_status.assert_called_once()

@patch("aura.providers.anthropic_provider.requests.post")
def test_generate_response(mock_post):
    mock_response = Mock()

    mock_response.json.return_value = {
        "content": [
            {
                "type": "text",
                "text": "AURA works",
            }
        ]
    }

    mock_post.return_value = mock_response

    provider = AnthropicProvider(api_key="test-key")
    result = provider.generate("Say hello")

    assert result == "AURA works"
    mock_response.raise_for_status.assert_called_once()

def test_empty_prompt():
    provider = AnthropicProvider(api_key="test-key")

    with pytest.raises(ValueError):
        provider.generate("   ")

def test_empty_model():
    provider = AnthropicProvider(api_key="test-key")

    with pytest.raises(ValueError):
        provider.generate("Hello", model=" ")

def test_invalid_max_tokens():
    provider = AnthropicProvider(api_key="test-key")

    with pytest.raises(ValueError):
        provider.generate("Hello", max_tokens=0)