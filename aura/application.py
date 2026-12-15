
import streamlit as st

from aura.ui.chat_page import render_chat_page
from aura.ui.mcp_management_page import render_mcp_management_page


def configure_page():
    """Configure the AURA application page."""

    st.set_page_config(
        page_title="AURA - AI Unified Reasoning Assistant",
        page_icon="\U0001F916",
        layout="wide"
    )


def render_home():
    """Render the AURA home page."""

    st.title("\U0001F916 AURA")
    st.subheader("AI Unified Reasoning Assistant")

    st.write(
        "Welcome to AURA! Your basic MCP-powered "
        "AI learning and demonstration platform."
    )

    st.divider()

    st.header("Project Information")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Current Phase", "Phase 4")

    with col2:
        st.metric("Project Status", "Integration and Demonstration")

    st.info(
        "AURA is a learning project designed to "
        "understand LLMs, MCP clients, MCP servers "
        "and AI tool integration."
    )


def main():
    """Start the AURA application."""

    configure_page()

    page = st.sidebar.radio(
        "Navigation",
        ["Home", "Chat", "MCP Management"]
    )

    if page == "Home":
        render_home()

    elif page == "Chat":
        render_chat_page()

    elif page == "MCP Management":
        render_mcp_management_page()


if __name__ == "__main__":
    main()
