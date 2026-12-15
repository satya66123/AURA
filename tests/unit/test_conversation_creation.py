
import json
from types import SimpleNamespace

import pytest

from aura.ui import chat_page


class MockSessionState(dict):
    """Support Streamlit-style session state access."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(name) from None

    def __setattr__(self, name, value):
        self[name] = value


@pytest.fixture
def conversation_environment(monkeypatch, tmp_path):
    """Prepare isolated conversation storage and session state."""

    mock_state = MockSessionState()

    mock_streamlit = SimpleNamespace(
        session_state=mock_state,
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

    return mock_state, tmp_path


def test_create_new_conversation(conversation_environment):
    state, _ = conversation_environment

    history = chat_page.create_new_conversation()

    assert state.conversation_history is history
    assert state.active_conversation_id == history.conversation_id
    assert state.chat_messages == []
    assert history.get_messages() == ()


def test_new_conversations_have_unique_ids(conversation_environment):
    state, _ = conversation_environment

    first = chat_page.create_new_conversation()
    second = chat_page.create_new_conversation()

    assert first.conversation_id != second.conversation_id
    assert state.active_conversation_id == second.conversation_id


def test_new_conversation_is_saved_as_json(conversation_environment):
    state, tmp_path = conversation_environment

    history = chat_page.create_new_conversation()

    conversation_file = (
        tmp_path
        / "conversations"
        / f"{history.conversation_id}.json"
    )

    assert conversation_file.exists()

    with conversation_file.open(
        "r",
        encoding="utf-8",
    ) as file:
        saved_data = json.load(file)

    assert saved_data["conversation_id"] == history.conversation_id
    assert saved_data["messages"] == []


def test_initialize_chat_creates_conversation(conversation_environment):
    state, _ = conversation_environment

    chat_page.initialize_chat()

    assert "conversation_history" in state
    assert "active_conversation_id" in state
    assert state.chat_messages == []


def test_new_conversation_clears_previous_messages(
    conversation_environment,
):
    state, _ = conversation_environment

    first = chat_page.create_new_conversation()

    state.chat_messages = [
        {
            "role": "user",
            "content": "Previous conversation",
        }
    ]

    first.add_user_message("Previous conversation")

    second = chat_page.create_new_conversation()

    assert second.conversation_id != first.conversation_id
    assert state.chat_messages == []
    assert second.get_messages() == ()


def test_active_conversation_messages_are_persisted(
    conversation_environment,
):
    state, tmp_path = conversation_environment

    history = chat_page.create_new_conversation()

    history.add_user_message("Hello AURA")
    history.add_assistant_message("Hello! How can I help?")

    state.chat_messages = [
        {"role": "user", "content": "Hello AURA"},
        {
            "role": "assistant",
            "content": "Hello! How can I help?",
        },
    ]

    chat_page.save_active_conversation()

    conversation_file = (
        tmp_path
        / "conversations"
        / f"{history.conversation_id}.json"
    )

    with conversation_file.open(
        "r",
        encoding="utf-8",
    ) as file:
        saved_data = json.load(file)

    assert len(saved_data["messages"]) == 2
    assert saved_data["messages"][0]["role"] == "user"
    assert saved_data["messages"][1]["role"] == "assistant"
