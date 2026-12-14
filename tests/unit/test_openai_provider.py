
import pytest
from unittest.mock import Mock, patch

from aura.providers.openai_provider import OpenAIProvider


def test_provider_initialization():
    provider = OpenAIProvider(api_key="test-key")

    assert provider.api_key == "test-key"
    assert provider.base_url == "https://api.openai.com/v1"
    assert provider.timeout == 120


def test_custom_base_url():
    provider = OpenAIProvider(
        api_key="test-key",
        base_url="https://example.com/v1/",
    )

    assert provider.base_url == "https://example.com/v1"


def test_missing_api_key():
    with patch.dict("os.environ", {}, clear=True):
        with pytest.raises(ValueError):
            OpenAIProvider()


@patch("aura.providers.openai_provider.requests.get")
def test_list_models(mock_get):
    mock_response = Mock()

    mock_response.json.return_value = {
        "data": [
            {"id": "gpt-4o-mini"},
            {"id": "gpt-4o"},
        ]
    }

    mock_get.return_value = mock_response

    provider = OpenAIProvider(api_key="test-key")
    models = provider.list_models()

    assert models == ["gpt-4o-mini", "gpt-4o"]
    mock_response.raise_for_status.assert_called_once()


@patch("aura.providers.openai_provider.requests.post")
def test_generate_response(mock_post):
    mock_response = Mock()

    mock_response.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": "AURA works"
                }
            }
        ]
    }

    mock_post.return_value = mock_response

    provider = OpenAIProvider(api_key="test-key")
    result = provider.generate("Say hello")

    assert result == "AURA works"
    mock_response.raise_for_status.assert_called_once()


def test_empty_prompt():
    provider = OpenAIProvider(api_key="test-key")

    with pytest.raises(ValueError):
        provider.generate("   ")


def test_empty_model():
    provider = OpenAIProvider(api_key="test-key")

    with pytest.raises(ValueError):
        provider.generate("Hello", model=" ")
