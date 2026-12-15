
import pytest
from unittest.mock import Mock, patch

from aura.knowledge.embedding_model_manager import EmbeddingModelManager


@pytest.fixture
def manager():
    return EmbeddingModelManager()


def mock_models():
    return {
        "models": [
            {"name": "nomic-embed-text:latest"},
            {"name": "mxbai-embed-large:latest"},
            {"name": "qwen2.5:1.5b"}
        ]
    }


def test_default_model(manager):
    assert manager.get_default_model() == "nomic-embed-text:latest"


def test_custom_model():
    manager = EmbeddingModelManager(model="mxbai-embed-large:latest")
    assert manager.get_default_model() == "mxbai-embed-large:latest"


def test_empty_model_raises_error():
    with pytest.raises(ValueError):
        EmbeddingModelManager(model="")


def test_empty_base_url_raises_error():
    with pytest.raises(ValueError):
        EmbeddingModelManager(base_url="")


def test_invalid_timeout_raises_error():
    with pytest.raises(ValueError):
        EmbeddingModelManager(timeout=0)


@patch("aura.knowledge.embedding_model_manager.requests.get")
def test_list_available_models(mock_get, manager):
    response = Mock()
    response.json.return_value = mock_models()
    mock_get.return_value = response

    models = manager.list_available_models()

    assert "nomic-embed-text:latest" in models
    assert "mxbai-embed-large:latest" in models
    mock_get.assert_called_once()


@patch("aura.knowledge.embedding_model_manager.requests.get")
def test_is_model_available(mock_get, manager):
    response = Mock()
    response.json.return_value = mock_models()
    mock_get.return_value = response

    assert manager.is_model_available("nomic-embed-text:latest") is True


@patch("aura.knowledge.embedding_model_manager.requests.get")
def test_model_not_available(mock_get, manager):
    response = Mock()
    response.json.return_value = mock_models()
    mock_get.return_value = response

    assert manager.is_model_available("unknown-model") is False


@patch("aura.knowledge.embedding_model_manager.requests.get")
def test_validate_available_model(mock_get, manager):
    response = Mock()
    response.json.return_value = mock_models()
    mock_get.return_value = response

    assert manager.validate_model("nomic-embed-text:latest") is True


@patch("aura.knowledge.embedding_model_manager.requests.get")
def test_validate_missing_model_raises_error(mock_get, manager):
    response = Mock()
    response.json.return_value = mock_models()
    mock_get.return_value = response

    with pytest.raises(ValueError, match="not installed"):
        manager.validate_model("unknown-model")


@patch("aura.knowledge.embedding_model_manager.requests.get")
def test_ollama_http_error(mock_get, manager):
    response = Mock()
    response.raise_for_status.side_effect = RuntimeError("Connection failed")
    mock_get.return_value = response

    with pytest.raises(RuntimeError):
        manager.list_available_models()


@patch("aura.knowledge.embedding_model_manager.EmbeddingGenerator")
@patch("aura.knowledge.embedding_model_manager.requests.get")
def test_create_generator(mock_get, mock_generator, manager):
    response = Mock()
    response.json.return_value = mock_models()
    mock_get.return_value = response

    manager.create_generator()

    mock_generator.assert_called_once_with(
        model="nomic-embed-text:latest",
        base_url="http://localhost:11434",
        timeout=60
    )


@patch("aura.knowledge.embedding_model_manager.EmbeddingGenerator")
@patch("aura.knowledge.embedding_model_manager.requests.get")
def test_create_generator_with_custom_model(
    mock_get,
    mock_generator,
    manager
):
    response = Mock()
    response.json.return_value = mock_models()
    mock_get.return_value = response

    manager.create_generator("mxbai-embed-large:latest")

    mock_generator.assert_called_once_with(
        model="mxbai-embed-large:latest",
        base_url="http://localhost:11434",
        timeout=60
    )


@patch("aura.knowledge.embedding_model_manager.requests.get")
def test_create_generator_rejects_missing_model(mock_get, manager):
    response = Mock()
    response.json.return_value = mock_models()
    mock_get.return_value = response

    with pytest.raises(ValueError, match="not installed"):
        manager.create_generator("unknown-model")
