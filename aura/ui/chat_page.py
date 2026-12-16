
from pathlib import Path

import streamlit as st

from aura.providers.provider_factory import ProviderFactory
from aura.providers.model_manager import ModelManager
from aura.providers.llm_service import LLMService

from aura.agents.conversation_history import ConversationHistory
from aura.storage.json_storage import JSONStorage
from aura.config.settings import settings


def get_conversation_storage():
    """Return JSON storage for AURA conversations."""

    storage_dir = settings.data_dir / "conversations"
    return JSONStorage(storage_dir)


def save_active_conversation():
    """Persist the active conversation."""

    history = st.session_state["conversation_history"]
    storage = get_conversation_storage()

    filename = f"{history.conversation_id}.json"

    return storage.save(filename, history.to_dict())


def load_conversation(conversation_id):
    """Load a saved conversation and make it active."""

    if (
        not isinstance(conversation_id, str)
        or not conversation_id
        or Path(conversation_id).name != conversation_id
    ):
        raise ValueError("Invalid conversation ID.")

    storage = get_conversation_storage()
    filename = f"{conversation_id}.json"

    conversation_data = storage.load(filename)

    if not isinstance(conversation_data, dict):
        raise ValueError("Invalid conversation data.")

    if conversation_data.get("conversation_id") != conversation_id:
        raise ValueError(
            "Conversation ID does not match the saved file."
        )

    messages = conversation_data.get("messages", [])

    if not isinstance(messages, list):
        raise ValueError("Invalid conversation messages.")

    history = ConversationHistory(conversation_id)
    chat_messages = []

    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("Invalid message record.")

        role = message.get("role")
        content = message.get("content")

        if not isinstance(content, str):
            raise ValueError(
                "Conversation message content must be text."
            )

        history.add_message(
            role=role,
            content=content,
        )

        chat_messages.append({
            "role": role,
            "content": content,
        })

    st.session_state["conversation_history"] = history
    st.session_state["active_conversation_id"] = conversation_id
    st.session_state["chat_messages"] = chat_messages

    return history


def create_new_conversation():
    """Create and persist a new conversation."""

    history = ConversationHistory()

    st.session_state["conversation_history"] = history
    st.session_state["active_conversation_id"] = (
        history.conversation_id
    )
    st.session_state["chat_messages"] = []

    save_active_conversation()

    return history


def initialize_chat():
    """Initialize the active chat without losing existing messages."""

    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = []

    if "conversation_history" not in st.session_state:
        history = ConversationHistory()

        for message in st.session_state["chat_messages"]:
            history.add_message(
                role=message["role"],
                content=message["content"],
            )

        st.session_state["conversation_history"] = history
        st.session_state["active_conversation_id"] = (
            history.conversation_id
        )

        save_active_conversation()

    elif "active_conversation_id" not in st.session_state:
        history = st.session_state["conversation_history"]

        st.session_state["active_conversation_id"] = (
            history.conversation_id
        )


def get_conversation_title(conversation_data, max_length=40):
    """Generate a readable title from the first user message."""

    messages = conversation_data.get("messages", [])

    for message in messages:
        if message.get("role") == "user":
            content = message.get("content", "").strip()

            if content:
                if len(content) > max_length:
                    return content[:max_length].rstrip() + "..."

                return content

    return "New conversation"


def get_saved_conversations():
    """Retrieve saved conversation summaries."""

    storage = get_conversation_storage()

    conversation_files = list(
        storage.storage_dir.glob("*.json")
    )

    conversation_files.sort(
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    conversations = []

    for file_path in conversation_files:
        try:
            conversation_data = storage.load(file_path.name)

            if not isinstance(conversation_data, dict):
                continue

            conversation_id = conversation_data.get(
                "conversation_id"
            )

            if not conversation_id:
                continue

            messages = conversation_data.get("messages", [])

            if not isinstance(messages, list):
                continue

            conversations.append({
                "conversation_id": conversation_id,
                "title": get_conversation_title(
                    conversation_data
                ),
                "message_count": len(messages),
            })

        except (OSError, ValueError, TypeError):
            continue

    return conversations


def render_conversation_controls():
    """Display conversation creation controls."""

    st.sidebar.subheader("Conversations")

    if st.sidebar.button(
        "＋ New Conversation",
        key="create_new_conversation",
    ):
        create_new_conversation()
        st.rerun()

    active_id = st.session_state.get(
        "active_conversation_id"
    )

    if active_id:
        st.sidebar.caption(f"Active ID: {active_id}")



def render_conversation_history():
                """Display saved conversations and allow switching or deletion."""

                st.sidebar.subheader("Conversation History")

                conversations = get_saved_conversations()

                if not conversations:
                    st.sidebar.info("No saved conversations yet.")
                    return

                session_state = getattr(st, "session_state", {})

                active_conversation_id = session_state.get(
                    "active_conversation_id"
                )

                for conversation in conversations:
                    conversation_id = conversation["conversation_id"]
                    title = conversation["title"]

                    is_active = active_conversation_id == conversation_id

                    st.sidebar.markdown(f"**{title}**")

                    if not is_active:
                        if st.sidebar.button(
                                f"Open: {title}",
                                key=f"open_conversation_{conversation_id}",
                        ):
                            try:
                                load_conversation(conversation_id)
                                if hasattr(st, "rerun"):
                                    st.rerun()
                            except (OSError, ValueError, TypeError) as error:
                                st.sidebar.error(
                                    f"Unable to open conversation: {error}"
                                )

                    if (
                            session_state.get("pending_delete_conversation_id")
                            == conversation_id
                    ):
                        st.sidebar.warning(
                            f"Are you sure you want to delete '{title}'?"
                        )

                        if st.sidebar.button(
                                "Confirm Delete",
                                key=f"confirm_delete_button_{conversation_id}",
                        ):
                            try:
                                deleted = delete_conversation(conversation_id)

                                if deleted:
                                    session_state[
                                        "pending_delete_conversation_id"
                                    ] = None

                                    if hasattr(st, "rerun"):
                                        st.rerun()
                                else:
                                    st.sidebar.error(
                                        "Conversation was not found."
                                    )

                            except (OSError, ValueError, TypeError) as error:
                                st.sidebar.error(
                                    f"Unable to delete conversation: {error}"
                                )

                        if st.sidebar.button(
                                "Cancel",
                                key=f"cancel_delete_{conversation_id}",
                        ):
                            session_state[
                                "pending_delete_conversation_id"
                            ] = None

                            if hasattr(st, "rerun"):
                                st.rerun()

                    else:
                        if st.sidebar.button(
                                "Delete",
                                key=f"delete_conversation_{conversation_id}",
                        ):
                            session_state[
                                "pending_delete_conversation_id"
                            ] = conversation_id

                            if hasattr(st, "rerun"):
                                st.rerun()

                    st.sidebar.caption(
                        f"Messages: {conversation['message_count']} "
                        f"| ID: {conversation_id}"
                    )

                    st.sidebar.divider()



def render_chat_messages():
    """Display messages from the active conversation."""

    for message in st.session_state["chat_messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])



def render_provider_model_selection():
    """Render AI provider and model selection."""

    provider_names = list(ProviderFactory.PROVIDERS.keys())

    if not provider_names:
        st.error("No AI providers are configured.")
        return None, None

    selected_provider = st.selectbox(
        "Select AI Provider",
        provider_names,
    )

    try:
        selection = ModelManager.get_model_selection(selected_provider)

        models = selection["models"]
        default_model = selection["default_model"]
        default_index = selection["default_index"]

        if not models:
            st.warning("No models are currently available.")
            return selected_provider, None

        if default_model not in models:
            st.warning(
                f"The configured default model for "
                f"{selected_provider} was not found "
                "in the available models."
            )
            default_index = 0

        elif (
            not isinstance(default_index, int)
            or isinstance(default_index, bool)
            or default_index < 0
            or default_index >= len(models)
        ):
            default_index = models.index(default_model)

        selected_model = st.selectbox(
            "Select AI Model",
            models,
            index=default_index,
            key=f"model_selection_{selected_provider}",
        )

        return selected_provider, selected_model

    except Exception as error:
        st.error(f"Unable to retrieve models: {error}")
        return selected_provider, None



def delete_conversation(conversation_id):
    """Delete a saved conversation safely."""

    if (
        not isinstance(conversation_id, str)
        or not conversation_id
        or Path(conversation_id).name != conversation_id
    ):
        raise ValueError("Invalid conversation ID.")

    storage = get_conversation_storage()
    filename = f"{conversation_id}.json"

    deleted = storage.delete(filename)

    if not deleted:
        return False

    active_conversation_id = st.session_state.get(
        "active_conversation_id"
    )

    if active_conversation_id == conversation_id:
        create_new_conversation()

    return True


def render_chat_page():
    """Render the unified AURA chat interface."""

    st.title("🤖 AURA")

    st.subheader("AI Unified Reasoning Assistant")

    st.caption(
        "Interact with your selected AI provider."
    )

    st.divider()

    initialize_chat()

    render_conversation_controls()
    render_conversation_history()

    selected_provider, selected_model = (
        render_provider_model_selection()
    )

    if selected_provider is None or selected_model is None:
        return

    st.divider()

    st.header("Chat with AURA")

    st.caption(
        f"Currently using {selected_provider} / {selected_model}"
    )

    render_chat_messages()

    prompt = st.chat_input("Ask AURA something...")

    if prompt and prompt.strip():
        user_message = prompt.strip()

        st.session_state["chat_messages"].append({
            "role": "user",
            "content": user_message,
        })

        st.session_state[
            "conversation_history"
        ].add_user_message(user_message)

        save_active_conversation()

        with st.chat_message("user"):
            st.markdown(user_message)

        try:
            service = LLMService()

            with st.chat_message("assistant"):
                with st.spinner("AURA is thinking..."):
                    response = service.generate_response(
                        provider_name=selected_provider,
                        model_name=selected_model,
                        prompt=user_message,
                    )

                if not isinstance(response, str):
                    raise TypeError(
                        "AI response must be a string."
                    )

                st.markdown(response)

            st.session_state["chat_messages"].append({
                "role": "assistant",
                "content": response,
            })

            st.session_state[
                "conversation_history"
            ].add_assistant_message(response)

            save_active_conversation()

        except Exception as error:
            st.error(
                f"Response generation failed: {error}"
            )
