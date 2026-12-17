# AURA – Project Notes

<p align="center">

![Project](https://img.shields.io/badge/Project-AURA-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![MCP](https://img.shields.io/badge/MCP-Integrated-purple)
![RAG](https://img.shields.io/badge/RAG-Implemented-orange)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA  
**Project Type:** AI Learning and Demonstration Platform

---

## 1. Project Objective

AURA was developed to explore and demonstrate how LLMs, MCP, AI agents, tool execution, multi-step workflows, and RAG work together in a Python application.

## 2. Technology Stack

| Area | Technology |
|---|---|
| Language | Python 3.11 |
| UI | Streamlit |
| Local LLM | Ollama |
| Cloud LLM integrations | OpenAI, Anthropic, Gemini |
| MCP | MCP Python SDK |
| MCP Server | FastMCP |
| Vector Database | ChromaDB |
| Embeddings | Ollama |
| Storage | JSON |
| Testing | Pytest |

## 3. Demonstration Defaults

| Purpose | Configuration |
|---|---|
| Chat model | `qwen2.5:1.5b` |
| Embedding model | `nomic-embed-text:latest` |
| Local model runtime | Ollama |

## 4. Development Roadmap

| Phase | Description | Status |
|---|---|---|
| 0 | General Foundation | Completed |
| 1 | MCP Fundamentals & Integration | Completed |
| 2 | AI Agents & Tool Calling | Completed |
| 3 | RAG & Knowledge Integration | Completed |
| 4 | AURA Integration & Demonstration | Completed |

## 5. Important Implemented Capabilities

- Multi-provider LLM integration.
- Provider and model selection.
- MCP client and server components.
- MCP tool discovery and STDIO execution.
- Agent reasoning and structured decisions.
- LLM-driven tool selection.
- Sequential and conditional workflows.
- Multi-step agent execution.
- Conversation-aware agent workflows.
- Document ingestion and text chunking.
- Embedding generation and vector retrieval.
- RAG context construction and source attribution.
- Streamlit chat and MCP management interfaces.

## 6. Demonstration Results

MCP tools:
- `add_numbers(10, 20)` → `30.0`
- `greet_user("AURA")` → `Hello, AURA! Welcome to AURA.`

Multi-step workflow:
- Two planned steps.
- Two successful executions.
- Zero failures.
- Zero skipped steps.

## 7. Important Limitations

- MCP Management UI controls track state; they do not independently manage live transport processes.
- Agent and RAG backend capabilities are not all exposed through the Streamlit Chat interface.
- The demonstrated tool-selection path uses structured prompts and JSON parsing.
- RAG source attribution does not independently verify every generated claim.

## 8. Testing Record

Recorded Phase 4.3 full regression:

**779 passed, 0 failed, in 38.13 seconds.**

---

**Project Status:** Completed  
**Document Status:** Completed