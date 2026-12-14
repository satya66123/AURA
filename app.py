
import streamlit as st


def main():
    """Initialize the AURA Streamlit application."""

    st.set_page_config(
        page_title="AURA - AI Unified Reasoning Assistant",
        page_icon="🤖",
        layout="wide"
    )

    st.title("🤖 AURA")
    st.subheader("AI Unified Reasoning Assistant")

    st.write(
        "Welcome to AURA! Your basic MCP-powered "
        "AI learning and demonstration platform."
    )

    st.divider()

    st.header("Project Information")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Current Phase", "Phase 0")

    with col2:
        st.metric("Project Status", "Foundation")

    st.info(
        "AURA is a learning project designed to "
        "understand LLMs, MCP clients, MCP servers "
        "and AI tool integration."
    )


if __name__ == "__main__":
    main()
