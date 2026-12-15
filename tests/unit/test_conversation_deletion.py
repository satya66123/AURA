
import pytest
from unittest.mock import MagicMock, patch

from aura.ui import chat_page
from aura.storage.json_storage import JSONStorage


@pytest.fixture
def deletion_environment(tmp_path, monkeypatch):
    """Create an isolated environment for conversation deletion."""

    storage = JSONStorage(tmp_path / "conversations")

    session_state = {
        "chat_messages": [],
    }

    streamlit_mock = MagicMock()
    streamlit_mock.session_state = session_state
    streamlit_mock.sidebar = MagicMock()
    streamlit_mock.rerun = MagicMock()

    monkeypatch.setattr(
        chat_page,
        "st",
        streamlit_mock,
    )

    monkeypatch.setattr(
        chat_page,
        "get_conversation_storage",
        lambda: storage,
    )

    return storage, session_state, streamlit_mock


def save_test_conversation(storage, conversation_id):
    """Save a sample conversation."""

    storage.save(
        f"{conversation_id}.json",
        {
            "conversation_id": conversation_id,
            "messages": [
                {
                    "role": "user",
                    "content": "Test conversation",
                }
            ],
        },
    )


def test_delete_saved_conversation(deletion_environment):
    storage, _, _ = deletion_environment

    save_test_conversation(
        storage,
        "conversation-delete-001",
    )

    result = chat_page.delete_conversation(
        "conversation-delete-001"
    )

    assert result is True
    assert not (
        storage.storage_dir / "conversation-delete-001.json"
    ).exists()


def test_delete_missing_conversation(deletion_environment):
    result = chat_page.delete_conversation(
        "missing-conversation"
    )

    assert result is False


def test_delete_rejects_invalid_conversation_id():
    with pytest.raises(ValueError):
        chat_page.delete_conversation("../invalid")


def test_delete_rejects_empty_conversation_id():
    with pytest.raises(ValueError):
        chat_page.delete_conversation("")


def test_delete_active_conversation_creates_new_one(
    deletion_environment,
    monkeypatch,
):
    storage, session_state, _ = deletion_environment

    save_test_conversation(
        storage,
        "active-conversation",
    )

    session_state["active_conversation_id"] = (
        "active-conversation"
    )

    session_state["chat_messages"] = [
        {
            "role": "user",
            "content": "Old message",
        }
    ]

    create_new_called = []

    def mock_create_new_conversation():
        create_new_called.append(True)

    monkeypatch.setattr(
        chat_page,
        "create_new_conversation",
        mock_create_new_conversation,
    )

    result = chat_page.delete_conversation(
        "active-conversation"
    )

    assert result is True

    assert not (
        storage.storage_dir / "active-conversation.json"
    ).exists()

    assert create_new_called == [True]


def test_delete_inactive_conversation_preserves_active_one(
    deletion_environment,
):
    storage, session_state, _ = deletion_environment

    save_test_conversation(
        storage,
        "inactive-conversation",
    )

    session_state["active_conversation_id"] = (
        "active-conversation"
    )

    session_state["chat_messages"] = [
        {
            "role": "user",
            "content": "Keep this message",
        }
    ]

    result = chat_page.delete_conversation(
        "inactive-conversation"
    )

    assert result is True

    assert (
        session_state["active_conversation_id"]
        == "active-conversation"
    )

    assert session_state["chat_messages"] == [
        {
            "role": "user",
            "content": "Keep this message",
        }
    ]
