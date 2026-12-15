
import pytest

from aura.agents.conversation_history import (
    ConversationHistory,
    ConversationMessage,
)


@pytest.fixture
def history():
    return ConversationHistory("aura-conversation-001")


def test_create_conversation_history(history):
    assert history.conversation_id == "aura-conversation-001"
    assert history.get_messages() == ()


def test_add_user_message(history):
    message = history.add_user_message("Hello AURA")

    assert message.role == "user"
    assert message.content == "Hello AURA"


def test_add_assistant_message(history):
    message = history.add_assistant_message("Hello! How can I help?")

    assert message.role == "assistant"
    assert message.content == "Hello! How can I help?"


def test_add_tool_message(history):
    message = history.add_tool_message("Calculation result: 30")

    assert message.role == "tool"
    assert message.content == "Calculation result: 30"


def test_preserve_message_order(history):
    history.add_user_message("Calculate 10 + 20")
    history.add_tool_message("30")
    history.add_assistant_message("The answer is 30.")

    messages = history.get_messages()

    assert [message.role for message in messages] == [
        "user",
        "tool",
        "assistant",
    ]


def test_get_recent_messages(history):
    history.add_user_message("First")
    history.add_assistant_message("Second")
    history.add_user_message("Third")

    recent = history.get_recent_messages(2)

    assert len(recent) == 2
    assert recent[0].content == "Second"
    assert recent[1].content == "Third"


def test_get_recent_messages_with_zero_limit(history):
    history.add_user_message("Hello")

    assert history.get_recent_messages(0) == ()


def test_reject_negative_message_limit(history):
    with pytest.raises(ValueError):
        history.get_recent_messages(-1)


def test_reject_invalid_message_role():
    with pytest.raises(ValueError):
        ConversationMessage("system", "Invalid role")


def test_reject_non_string_message_content():
    with pytest.raises(TypeError):
        ConversationMessage("user", 123)


def test_generate_message_ids(history):
    first = history.add_user_message("First")
    second = history.add_user_message("Second")

    assert first.message_id
    assert second.message_id
    assert first.message_id != second.message_id


def test_clear_conversation_history(history):
    history.add_user_message("Hello")
    history.add_assistant_message("Hi")

    history.clear()

    assert history.get_messages() == ()


def test_serialize_conversation_history(history):
    history.add_user_message("Hello")
    history.add_assistant_message("Welcome to AURA")

    data = history.to_dict()

    assert data["conversation_id"] == "aura-conversation-001"
    assert len(data["messages"]) == 2
    assert data["messages"][0]["role"] == "user"
    assert data["messages"][1]["role"] == "assistant"


def test_conversation_ids_are_unique():
    first = ConversationHistory()
    second = ConversationHistory()

    assert first.conversation_id != second.conversation_id


def test_message_ids_are_unique():
    first = ConversationMessage("user", "Hello")
    second = ConversationMessage("user", "Hello")

    assert first.message_id != second.message_id
