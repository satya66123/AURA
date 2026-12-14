
import streamlit as st

from aura.providers.provider_factory import ProviderFactory
from aura.providers.model_manager import ModelManager
from aura.providers.llm_service import LLMService


def render_chat_page():
    """Render the basic AURA conversational interface."""

    st.title("AURA - AI Unified Reasoning Assistant")
    st.caption("Interact with your selected AI provider.")

    provider_names = list(ProviderFactory.PROVIDERS.keys())

    selected_provider = st.selectbox(
        "Select AI Provider",
        provider_names
    )

    try:

        models = ModelManager.get_models(selected_provider)

        if not models:
            st.warning("No models are currently available.")
            return

        default_model = ModelManager.get_default_model(selected_provider)

        if default_model is None:
            st.warning(
                f"The configured default model for {selected_provider} "
                "was not found in the available models."
            )
            default_index = 0
        else:
            default_index = models.index(default_model)

        selected_model = st.selectbox(
            "Select AI Model",
            models,
            index=default_index,
            key=f"model_selection_{selected_provider}"
        )


    except Exception as error:
        st.error(f"Unable to retrieve models: {error}")
        return

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask AURA something...")

    if prompt:
        st.session_state.chat_messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user"):
            st.markdown(prompt)

        try:
            service = LLMService()

            with st.chat_message("assistant"):
                with st.spinner("AURA is thinking..."):
                    response = service.generate_response(
                        provider_name=selected_provider,
                        model_name=selected_model,
                        prompt=prompt
                    )

                st.markdown(response)

            st.session_state.chat_messages.append(
                {"role": "assistant", "content": response}
            )

        except Exception as error:
            st.error(f"Response generation failed: {error}")
