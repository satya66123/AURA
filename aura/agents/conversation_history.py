
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


@dataclass(frozen=True)
class ConversationMessage:
    role: str
    content: str
    message_id: str = ""

    def __post_init__(self):
        allowed_roles = {"user", "assistant", "tool"}

        if self.role not in allowed_roles:
            raise ValueError("Unsupported conversation message role.")

        if not isinstance(self.content, str):
            raise TypeError("Message content must be a string.")

        if not self.message_id:
            object.__setattr__(self, "message_id", str(uuid4()))


class ConversationHistory:
    """Maintains messages belonging to an agent conversation."""

    def __init__(self, conversation_id: str | None = None):
        self.conversation_id = conversation_id or str(uuid4())
        self.messages: list[ConversationMessage] = []

    def add_message(self, role: str, content: str) -> ConversationMessage:
        message = ConversationMessage(
            role=role,
            content=content,
        )
        self.messages.append(message)
        return message

    def add_user_message(self, content: str) -> ConversationMessage:
        return self.add_message("user", content)

    def add_assistant_message(self, content: str) -> ConversationMessage:
        return self.add_message("assistant", content)

    def add_tool_message(self, content: str) -> ConversationMessage:
        return self.add_message("tool", content)

    def get_messages(self) -> tuple[ConversationMessage, ...]:
        return tuple(self.messages)

    def get_recent_messages(self, limit: int) -> tuple[ConversationMessage, ...]:
        if not isinstance(limit, int) or isinstance(limit, bool) or limit < 0:
            raise ValueError("Limit must be a non-negative integer.")

        if limit == 0:
            return ()

        return tuple(self.messages[-limit:])

    def clear(self) -> None:
        self.messages.clear()

    def to_dict(self) -> dict[str, Any]:
        return {
            "conversation_id": self.conversation_id,
            "messages": [
                {
                    "message_id": message.message_id,
                    "role": message.role,
                    "content": message.content,
                }
                for message in self.messages
            ],
        }
