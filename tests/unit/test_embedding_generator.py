import pytest
from unittest.mock import Mock, patch

import requests

from aura.knowledge.embedding_generator import EmbeddingGenerator


def test_default_model():
    generator = EmbeddingGenerator()

    assert generator.model == "nomic-embed-text:latest"


def test_custom_model():
    generator = EmbeddingGenerator(
        model="mxbai-embed-large:latest"
    )

    assert generator.model == "mxbai-embed-large:latest"


def test_empty_model_rejected():
    with pytest.raises(ValueError):
        EmbeddingGenerator(model="")


def test_invalid_timeout_rejected():
    with pytest.raises(ValueError):
        EmbeddingGenerator(timeout=0)


def test_generate_embedding():
    generator = EmbeddingGenerator()

    mock_response = Mock()
    mock_response.json.return_value = {
        "embeddings": [[0.1, 0.2, 0.3]]
    }

    with patch(
        "aura.knowledge.embedding_generator.requests.post",
        return_value=mock_response
    ) as mock_post:
        embedding = generator.generate_embedding("Hello AURA")

    assert embedding == [0.1, 0.2, 0.3]
    mock_post.assert_called_once()


def test_generate_embedding_sends_correct_payload():
    generator = EmbeddingGenerator()

    mock_response = Mock()
    mock_response.json.return_value = {
        "embeddings": [[0.1, 0.2]]
    }

    with patch(
        "aura.knowledge.embedding_generator.requests.post",
        return_value=mock_response
    ) as mock_post:
        generator.generate_embedding("Hello AURA")

    args, kwargs = mock_post.call_args

    assert args[0] == "http://localhost:11434/api/embed"
    assert kwargs["json"]["model"] == "nomic-embed-text:latest"
    assert kwargs["json"]["input"] == "Hello AURA"


def test_empty_text_rejected():
    generator = EmbeddingGenerator()

    with pytest.raises(ValueError):
        generator.generate_embedding("")


def test_non_string_input_rejected():
    generator = EmbeddingGenerator()

    with pytest.raises(TypeError):
        generator.generate_embedding(123)


def test_empty_embedding_response_rejected():
    generator = EmbeddingGenerator()

    mock_response = Mock()
    mock_response.json.return_value = {"embeddings": [[]]}

    with patch(
        "aura.knowledge.embedding_generator.requests.post",
        return_value=mock_response
    ):
        with pytest.raises(ValueError):
            generator.generate_embedding("Hello AURA")


def test_http_error_propagated():
    generator = EmbeddingGenerator()

    mock_response = Mock()
    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("Server error")
    )

    with patch(
        "aura.knowledge.embedding_generator.requests.post",
        return_value=mock_response
    ):
        with pytest.raises(requests.exceptions.HTTPError):
            generator.generate_embedding("Hello AURA")


def test_generate_multiple_embeddings():
    generator = EmbeddingGenerator()

    mock_response = Mock()
    mock_response.json.return_value = {
        "embeddings": [
            [0.1, 0.2],
            [0.3, 0.4]
        ]
    }

    with patch(
        "aura.knowledge.embedding_generator.requests.post",
        return_value=mock_response
    ):
        embeddings = generator.generate_embeddings(
            ["First document", "Second document"]
        )

    assert len(embeddings) == 2
    assert embeddings[0] == [0.1, 0.2]
    assert embeddings[1] == [0.3, 0.4]


def test_empty_list_returns_empty_result():
    generator = EmbeddingGenerator()

    assert generator.generate_embeddings([]) == []


def test_invalid_batch_input_rejected():
    generator = EmbeddingGenerator()

    with pytest.raises(TypeError):
        generator.generate_embeddings("Hello")


def test_empty_text_in_batch_rejected():
    generator = EmbeddingGenerator()

    with pytest.raises(ValueError):
        generator.generate_embeddings(["Hello", ""])


def test_wrong_number_of_embeddings_rejected():
    generator = EmbeddingGenerator()

    mock_response = Mock()
    mock_response.json.return_value = {
        "embeddings": [[0.1, 0.2]]
    }

    with patch(
        "aura.knowledge.embedding_generator.requests.post",
        return_value=mock_response
    ):
        with pytest.raises(ValueError):
            generator.generate_embeddings(
                ["First", "Second"]
            )