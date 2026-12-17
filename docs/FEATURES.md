# AURA – Features

<p align="center">

![Project](https://img.shields.io/badge/Project-AURA-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)
![LLM](https://img.shields.io/badge/LLM-Multi--Provider-orange)
![MCP](https://img.shields.io/badge/MCP-Integrated-purple)
![RAG](https://img.shields.io/badge/RAG-Implemented-success)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA

---

## 1. Application Features

- Streamlit-based application.
- Home page.
- Unified Chat page.
- MCP Management page.
- Provider selection.
- Model selection.
- Conversation creation and switching.
- Conversation history display.
- Conversation deletion.
- Local JSON conversation persistence.

## 2. Multi-Provider LLM Integration

Supported provider integrations:

- Ollama.
- OpenAI.
- Anthropic.
- Gemini.

Demonstration defaults:

- Chat model: `qwen2.5:1.5b`.
- Embedding model: `nomic-embed-text:latest`.

## 3. MCP Integration

- MCP client lifecycle management.
- FastMCP server development.
- Tool registration.
- Resource registration.
- Prompt registration.
- MCP capability discovery.
- STDIO communication.
- MCP tool execution.
- Execution result processing.

Demonstration tools:

- `add_numbers`
- `greet_user`

## 4. AI Agent Capabilities

- Agent reasoning and decision-making.
- Structured reasoning response parsing.
- LLM-driven tool selection.
- Tool schema validation.
- MCP tool execution.
- Sequential tool execution.
- Conditional workflow execution.
- Multi-step reasoning and execution.
- Conversation-aware agent workflows.
- Knowledge-aware response generation.

## 5. RAG and Knowledge Integration

- PDF, TXT, and Markdown ingestion.
- Text extraction.
- Input validation.
- Text cleaning.
- Text chunking.
- Embedding generation.
- Embedding model management.
- ChromaDB vector storage.
- Semantic retrieval.
- Metadata filtering.
- Retrieval ranking.
- Context construction.
- RAG response generation.
- Source attribution.

## 6. Testing and Validation

- Pytest-based automated tests.
- Focused component tests.
- Workflow tests.
- Full regression validation.

Recorded final Phase 4.3 result:

![Tests](https://img.shields.io/badge/Tests-779%20Passed-brightgreen)
![Failures](https://img.shields.io/badge/Failures-0-success)

## 7. Implementation Boundaries

- Some backend agent and RAG features are demonstrated through scripts rather than the Streamlit Chat interface.
- MCP UI lifecycle controls do not independently establish live transport connections.
- The demonstrated tool-selection workflow uses structured prompt/JSON parsing.

---

**Document Status:** Completed  
**Project:** AURA – AI Unified Reasoning Assistant