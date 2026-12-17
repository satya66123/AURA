# AURA – System Architecture

<p align="center">

![Project](https://img.shields.io/badge/Project-AURA-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit)
![MCP](https://img.shields.io/badge/Protocol-MCP-purple)
![RAG](https://img.shields.io/badge/Architecture-RAG-orange)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA

---

## 1. Architecture Overview

AURA follows a modular Python application architecture that brings together LLM providers, MCP communication, AI agent workflows, knowledge retrieval, and a Streamlit user interface.

The architecture is designed for learning and demonstrating how these components interact.

## 2. High-Level Architecture

```text
                  AURA APPLICATION
                         |
                  Streamlit UI
                         |
          +--------------+--------------+
          |              |              |
        Home            Chat       MCP Management
                         |
                 Provider Selection
                         |
                    LLMService
                         |
                Provider Factory
                         |
          +--------------+--------------+
          |              |              |
        Ollama         OpenAI       Anthropic
                         |
                       Gemini

                  AGENT LAYER
                         |
              +----------+----------+
              |          |          |
           Reasoning  Tool Calling  RAG
              |          |          |
              |       MCP Tools  Knowledge
              |          |       Retrieval
              +----------+----------+
                         |
                 Workflow Execution
                         |
                  Results and Context
```

## 3. Application Layer

**Location:** `aura/application.py` and `aura/ui/`

Responsibilities:
- Streamlit application initialization.
- Page configuration.
- Navigation between application pages.
- Chat interface rendering.
- MCP management interface rendering.

Main pages:
- Home
- Chat
- MCP Management

## 4. LLM Provider Layer

**Location:** `aura/providers/`

The provider layer manages communication with configured LLM services.

Supported providers:
- Ollama
- OpenAI
- Anthropic
- Gemini

Main components:
- `LLMService`
- `ProviderFactory`
- Provider-specific implementations
- Model configuration and selection

The default local chat model used in demonstrations is `qwen2.5:1.5b`.

## 5. MCP Layer

**Location:** `aura/mcp/`

The MCP layer provides server management, capability registration, discovery, and tool execution.

Main components:

| Component | Responsibility |
|---|---|
| MCP Client | Client lifecycle |
| MCP Server | FastMCP server |
| Discovery | Tool discovery |
| Execution | STDIO tool execution |
| Capabilities | Tools, resources, and prompts |
| Session | Session lifecycle management |

Demonstration tools:
- `add_numbers`
- `greet_user`

## 6. AI Agent Layer

**Location:** `aura/agents/`

The agent layer coordinates reasoning, tool selection, knowledge retrieval, and workflow execution.

Implemented capabilities:
- LLM reasoning.
- Structured decision parsing.
- LLM-driven tool selection.
- MCP tool execution.
- Sequential workflows.
- Conditional workflows.
- Multi-step workflows.
- Conversation-aware execution.
- Knowledge-aware responses.

The `AIAgent` coordinates these capabilities through injected dependencies.

## 7. Knowledge and RAG Layer

**Location:** `aura/knowledge/` and related agent components.

The RAG pipeline follows this general flow:

```text
Knowledge Documents
        |
   Text Extraction
        |
   Text Processing
        |
      Chunking
        |
  Embedding Generation
        |
   ChromaDB Storage
        |
  Semantic Retrieval
        |
  Retrieval Ranking
        |
 Context Construction
        |
  LLM Response Generation
        |
  Source Attribution
```

The default embedding model used in demonstrations is `nomic-embed-text:latest` through Ollama.

## 8. Storage Layer

AURA uses local JSON storage for conversation persistence and ChromaDB for vector-based knowledge storage.

Responsibilities:
- Save conversation history.
- Load previous conversations.
- Delete stored conversations.
- Store and retrieve document embeddings.

## 9. Testing Layer

**Location:** `tests/`

Pytest is used to validate individual components and application workflows.

Recorded final Phase 4.3 regression result:

![Tests](https://img.shields.io/badge/Tests-779%20Passed-brightgreen)
![Failures](https://img.shields.io/badge/Failures-0-success)

## 10. Architecture Limitations

- The MCP Management UI tracks lifecycle state but does not itself launch or terminate real MCP transport processes.
- Agent and RAG backend capabilities are not all exposed through the Streamlit Chat interface.
- Demonstrated LLM tool selection uses structured prompt and JSON parsing rather than native provider-specific function calling.
- RAG source attribution does not independently verify every generated claim.

AURA is a learning and demonstration platform, not a production-ready architecture.

---

**Document Status:** Completed  
**Project:** AURA – AI Unified Reasoning Assistant