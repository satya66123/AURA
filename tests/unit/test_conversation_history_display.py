
import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from aura.ui import chat_page


@pytest.fixture
def history_environment(monkeypatch, tmp_path):
    """Prepare isolated conversation storage and Streamlit sidebar."""

    sidebar = MagicMock()

    mock_streamlit = SimpleNamespace(sidebar=sidebar)

    monkeypatch.setattr(
        chat_page,
        "st",
        mock_streamlit,
    )

    monkeypatch.setattr(
        chat_page,
        "settings",
        SimpleNamespace(data_dir=tmp_path),
    )

    storage = chat_page.get_conversation_storage()

    return storage, sidebar


def test_get_conversation_title_from_first_user_message():
    data = {
        "messages": [
            {
                "role": "assistant",
                "content": "Hello!",
            },
            {
                "role": "user",
                "content": "Explain MCP architecture",
            },
        ]
    }

    assert (
        chat_page.get_conversation_title(data)
        == "Explain MCP architecture"
    )


def test_get_conversation_title_truncates_long_message():
    data = {
        "messages": [
            {
                "role": "user",
                "content": "A" * 60,
            }
        ]
    }

    title = chat_page.get_conversation_title(data)

    assert len(title) == 43
    assert title.endswith("...")


def test_get_conversation_title_for_empty_conversation():
    data = {"messages": []}

    assert (
        chat_page.get_conversation_title(data)
        == "New conversation"
    )


def test_get_saved_conversations_returns_saved_history(
    history_environment,
):
    storage, _ = history_environment

    storage.save(
        "conversation-001.json",
        {
            "conversation_id": "conversation-001",
            "messages": [
                {
                    "role": "user",
                    "content": "Explain Python",
                },
                {
                    "role": "assistant",
                    "content": "Python is a programming language.",
                },
            ],
        },
    )

    conversations = chat_page.get_saved_conversations()

    assert len(conversations) == 1
    assert conversations[0]["conversation_id"] == "conversation-001"
    assert conversations[0]["title"] == "Explain Python"
    assert conversations[0]["message_count"] == 2


def test_get_saved_conversations_returns_empty_list(
    history_environment,
):
    conversations = chat_page.get_saved_conversations()

    assert conversations == []


def test_get_saved_conversations_sorts_newest_first(
    history_environment,
):
    storage, _ = history_environment

    storage.save(
        "older.json",
        {
            "conversation_id": "older",
            "messages": [
                {
                    "role": "user",
                    "content": "Older conversation",
                }
            ],
        },
    )

    storage.save(
        "newer.json",
        {
            "conversation_id": "newer",
            "messages": [
                {
                    "role": "user",
                    "content": "Newer conversation",
                }
            ],
        },
    )

    older_file = storage.storage_dir / "older.json"
    newer_file = storage.storage_dir / "newer.json"

    older_file.touch()
    newer_file.touch()

    conversations = chat_page.get_saved_conversations()

    assert conversations[0]["conversation_id"] == "newer"
    assert conversations[1]["conversation_id"] == "older"


def test_get_saved_conversations_ignores_invalid_json(
    history_environment,
):
    storage, _ = history_environment

    invalid_file = storage.storage_dir / "invalid.json"
    invalid_file.write_text(
        "{invalid json",
        encoding="utf-8",
    )

    storage.save(
        "valid.json",
        {
            "conversation_id": "valid",
            "messages": [],
        },
    )

    conversations = chat_page.get_saved_conversations()

    assert len(conversations) == 1
    assert conversations[0]["conversation_id"] == "valid"


def test_get_saved_conversations_ignores_missing_conversation_id(
    history_environment,
):
    storage, _ = history_environment

    storage.save(
        "invalid_record.json",
        {
            "messages": [],
        },
    )

    conversations = chat_page.get_saved_conversations()

    assert conversations == []


def test_render_conversation_history_displays_saved_conversations(
    history_environment,
    monkeypatch,
):
    _, sidebar = history_environment

    monkeypatch.setattr(
        chat_page,
        "get_saved_conversations",
        lambda: [
            {
                "conversation_id": "conversation-001",
                "title": "Explain MCP",
                "message_count": 4,
            }
        ],
    )

    chat_page.render_conversation_history()

    sidebar.subheader.assert_called_once_with(
        "Conversation History"
    )

    sidebar.markdown.assert_called_once_with(
        "**Explain MCP**"
    )

    sidebar.caption.assert_called_once_with(
        "Messages: 4 | ID: conversation-001"
    )


def test_render_conversation_history_displays_empty_message(
    history_environment,
    monkeypatch,
):
    _, sidebar = history_environment

    monkeypatch.setattr(
        chat_page,
        "get_saved_conversations",
        lambda: [],
    )

    chat_page.render_conversation_history()

    sidebar.info.assert_called_once_with(
        "No saved conversations yet."
    )
