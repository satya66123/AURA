
from unittest.mock import MagicMock, patch

import pytest

from aura.providers.model_manager import ModelManager


@patch("aura.providers.model_manager.ProviderFactory.get_provider")
def test_get_models_returns_available_models(mock_get_provider):
    mock_provider = MagicMock()
    mock_provider.list_models.return_value = ["model-a", "model-b"]
    mock_get_provider.return_value = mock_provider

    models = ModelManager.get_models("ollama")

    assert models == ["model-a", "model-b"]


@patch("aura.providers.model_manager.ProviderFactory.get_provider")
def test_get_models_rejects_non_list_result(mock_get_provider):
    mock_provider = MagicMock()
    mock_provider.list_models.return_value = "model-a"
    mock_get_provider.return_value = mock_provider

    with pytest.raises(TypeError):
        ModelManager.get_models("ollama")


@patch("aura.providers.model_manager.ProviderFactory.get_provider")
def test_validate_model_returns_true_for_available_model(mock_get_provider):
    mock_provider = MagicMock()
    mock_provider.list_models.return_value = ["model-a", "model-b"]
    mock_get_provider.return_value = mock_provider

    assert ModelManager.validate_model("ollama", "model-a") is True


@patch("aura.providers.model_manager.ProviderFactory.get_provider")
def test_validate_model_returns_false_for_unavailable_model(mock_get_provider):
    mock_provider = MagicMock()
    mock_provider.list_models.return_value = ["model-a", "model-b"]
    mock_get_provider.return_value = mock_provider

    assert ModelManager.validate_model("ollama", "model-c") is False


def test_validate_model_rejects_empty_model_name():
    with pytest.raises(ValueError, match="Model name cannot be empty"):
        ModelManager.validate_model("ollama", "")


@patch("aura.providers.model_manager.ProviderFactory.get_provider")
def test_get_default_model_returns_first_model(mock_get_provider):
    mock_provider = MagicMock()
    mock_provider.list_models.return_value = ["model-a", "model-b"]
    mock_get_provider.return_value = mock_provider

    assert ModelManager.get_default_model("ollama") == "model-a"


@patch("aura.providers.model_manager.ProviderFactory.get_provider")
def test_get_default_model_returns_none_when_empty(mock_get_provider):
    mock_provider = MagicMock()
    mock_provider.list_models.return_value = []
    mock_get_provider.return_value = mock_provider

    assert ModelManager.get_default_model("ollama") is None
