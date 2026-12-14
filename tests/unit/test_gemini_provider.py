
import pytest
from unittest.mock import Mock, patch

from aura.providers.gemini_provider import GeminiProvider

def test_provider_initialization():
    provider = GeminiProvider(api_key="test-key")

    assert provider.api_key == "test-key"
    assert provider.base_url == (
        "https://generativelanguage.googleapis.com/v1beta"
    )
    assert provider.timeout == 120

def test_custom_base_url():
    provider = GeminiProvider(
        api_key="test-key",
        base_url="https://example.com/v1beta/",
    )

    assert provider.base_url == "https://example.com/v1beta"

def test_missing_api_key():
    with patch.dict("os.environ", {}, clear=True):
        with pytest.raises(ValueError):
            GeminiProvider()

@patch("aura.providers.gemini_provider.requests.get")
def test_list_models(mock_get):
    mock_response = Mock()

    mock_response.json.return_value = {
        "models": [
            {
                "name": "models/gemini-2.5-flash",
                "supportedGenerationMethods": [
                    "generateContent"
                ],
            },
            {
                "name": "models/text-embedding-004",
                "supportedGenerationMethods": [
                    "embedContent"
                ],
            },
            {
                "name": "models/gemini-2.5-pro",
                "supportedGenerationMethods": [
                    "generateContent"
                ],
            },
        ]
    }

    mock_get.return_value = mock_response

    provider = GeminiProvider(api_key="test-key")
    models = provider.list_models()

    assert models == [
        "gemini-2.5-flash",
        "gemini-2.5-pro",
    ]

    mock_response.raise_for_status.assert_called_once()

@patch("aura.providers.gemini_provider.requests.post")
def test_generate_response(mock_post):
    mock_response = Mock()

    mock_response.json.return_value = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {"text": "AURA "},
                        {"text": "works"},
                    ]
                }
            }
        ]
    }

    mock_post.return_value = mock_response

    provider = GeminiProvider(api_key="test-key")
    result = provider.generate("Say hello")

    assert result == "AURA works"
    mock_response.raise_for_status.assert_called_once()

def test_empty_prompt():
    provider = GeminiProvider(api_key="test-key")

    with pytest.raises(ValueError):
        provider.generate("   ")

def test_empty_model():
    provider = GeminiProvider(api_key="test-key")

    with pytest.raises(ValueError):
        provider.generate("Hello", model=" ")

def test_invalid_max_tokens():
    provider = GeminiProvider(api_key="test-key")

    with pytest.raises(ValueError):
        provider.generate("Hello", max_tokens=0)