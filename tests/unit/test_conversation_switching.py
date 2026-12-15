
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from aura.ui import chat_page


@pytest.fixture
def switching_environment(monkeypatch, tmp_path):
    """Prepare isolated storage and Streamlit session state."""

    session_state = {}

    sidebar = MagicMock()
    mock_streamlit = SimpleNamespace(
        session_state=session_state,
        sidebar=sidebar,
        rerun=MagicMock(),
    )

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

    return storage, session_state, mock_streamlit


def save_test_conversation(storage, conversation_id, messages):
    storage.save(
        f"{conversation_id}.json",
        {
            "conversation_id": conversation_id,
            "messages": messages,
        },
    )


def test_load_conversation_restores_saved_messages(
    switching_environment,
):
    storage, session_state, _ = switching_environment

    messages = [
        {"role": "user", "content": "Explain MCP"},
        {"role": "assistant", "content": "MCP connects AI applications to tools."},
    ]

    save_test_conversation(storage, "conversation-001", messages)

    history = chat_page.load_conversation("conversation-001")

    assert session_state["active_conversation_id"] == "conversation-001"
    assert session_state["chat_messages"] == messages
    assert len(history.get_messages()) == 2


def test_load_conversation_restores_message_order(
    switching_environment,
):
    storage, _, _ = switching_environment

    messages = [
        {"role": "user", "content": "First"},
        {"role": "tool", "content": "Tool result"},
        {"role": "assistant", "content": "Final answer"},
    ]

    save_test_conversation(storage, "conversation-002", messages)

    history = chat_page.load_conversation("conversation-002")

    restored = history.get_messages()

    assert [message.role for message in restored] == [
        "user",
        "tool",
        "assistant",
    ]

    assert [message.content for message in restored] == [
        "First",
        "Tool result",
        "Final answer",
    ]


def test_load_conversation_replaces_previous_active_conversation(
    switching_environment,
):
    storage, session_state, _ = switching_environment

    save_test_conversation(
        storage,
        "conversation-003",
        [
            {"role": "user", "content": "Previous conversation"},
        ],
    )

    session_state["active_conversation_id"] = "old-conversation"
    session_state["chat_messages"] = [
        {"role": "user", "content": "Old message"},
    ]

    chat_page.load_conversation("conversation-003")

    assert session_state["active_conversation_id"] == "conversation-003"
    assert session_state["chat_messages"] == [
        {"role": "user", "content": "Previous conversation"},
    ]


def test_load_conversation_handles_empty_conversation(
    switching_environment,
):
    storage, session_state, _ = switching_environment

    save_test_conversation(
        storage,
        "conversation-004",
        [],
    )

    history = chat_page.load_conversation("conversation-004")

    assert history.get_messages() == ()
    assert session_state["chat_messages"] == []
    assert session_state["active_conversation_id"] == "conversation-004"


def test_load_conversation_missing_file_raises_error(
    switching_environment,
):
    with pytest.raises(FileNotFoundError):
        chat_page.load_conversation("missing-conversation")


def test_load_conversation_rejects_invalid_id(
    switching_environment,
):
    with pytest.raises(ValueError):
        chat_page.load_conversation("../invalid")


def test_load_conversation_rejects_mismatched_id(
    switching_environment,
):
    storage, _, _ = switching_environment

    storage.save(
        "conversation-005.json",
        {
            "conversation_id": "different-id",
            "messages": [],
        },
    )

    with pytest.raises(ValueError):
        chat_page.load_conversation("conversation-005")


def test_load_conversation_rejects_invalid_message_content(
    switching_environment,
):
    storage, _, _ = switching_environment

    save_test_conversation(
        storage,
        "conversation-006",
        [
            {"role": "user", "content": 123},
        ],
    )

    with pytest.raises(ValueError):
        chat_page.load_conversation("conversation-006")


def test_loading_conversation_does_not_modify_other_saved_files(
    switching_environment,
):
    storage, _, _ = switching_environment

    first_messages = [
        {"role": "user", "content": "First conversation"},
    ]

    second_messages = [
        {"role": "user", "content": "Second conversation"},
    ]

    save_test_conversation(storage, "conversation-007", first_messages)
    save_test_conversation(storage, "conversation-008", second_messages)

    chat_page.load_conversation("conversation-007")

    assert storage.load("conversation-008.json")["messages"] == second_messages
