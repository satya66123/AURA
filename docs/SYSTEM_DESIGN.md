# AURA – System Design

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Architecture](https://img.shields.io/badge/Architecture-Modular-purple)
![MCP](https://img.shields.io/badge/Integration-MCP-orange)
![RAG](https://img.shields.io/badge/Knowledge-RAG-green)

## 1. Overview

AURA (AI Unified Reasoning Assistant) is a Python-based learning and demonstration platform exploring LLM integration, Model Context Protocol (MCP), agent workflows, and Retrieval-Augmented Generation (RAG).

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.11 |
| User interface | Streamlit |
| AI providers | Ollama, OpenAI, Anthropic, Gemini |
| MCP server | FastMCP |
| MCP integration | MCP Python SDK |
| MCP transport | STDIO |
| Vector database | ChromaDB |
| Embeddings | Ollama |
| Document processing | pypdf |
| Persistence | JSON |
| Testing | Pytest |

## 3. High-Level Architecture

```text
             User
              |
              v
       Streamlit Application
              |
       +------+------+
       |      |      |
      Home   Chat   MCP Management
              |
              v
       AI Provider Integration
              |
       +------+------+
       |             |
      LLM         Conversation
     Service       Storage
       |
       v
   Agent Components
       |
   +---+-----------+
   |               |
MCP Tool        RAG / Knowledge
Execution       Retrieval
   |               |
   v               v
FastMCP Server   ChromaDB
```

This diagram represents the major project capabilities. It does not imply that every backend component is connected to the Streamlit chat workflow.

## 4. Major Components

- **Streamlit Application:** Provides Home, Chat, and MCP Management pages.
- **LLM Integration:** Supports multiple AI providers and model selection.
- **Conversation Storage:** Persists chat conversations using local JSON files.
- **MCP Server:** Uses FastMCP and provides registered tools.
- **MCP Tool Execution:** Uses STDIO transport and MCP sessions to discover and execute tools.
- **Agent Components:** Demonstrate structured reasoning, tool selection, and multi-step workflows.
- **RAG Components:** Demonstrate document processing, embeddings, vector storage, and knowledge retrieval.

## 5. MCP Tools

The default MCP server registers:

- `add_numbers` – adds two numbers.
- `greet_user` – generates a greeting for a user.

MCP tool discovery and execution have been verified using STDIO transport.

## 6. RAG Design

The RAG demonstration follows this general workflow:

1. Load supported documents.
2. Extract and divide text into chunks.
3. Generate embeddings using Ollama.
4. Store vectors in ChromaDB.
5. Retrieve relevant chunks.
6. Use retrieved context in reasoning demonstrations.

## 7. Design Limitations

- The backend agent and RAG demonstrations are not fully integrated into the Streamlit chat workflow.
- The MCP management page displays lifecycle and connection state; its controls do not establish or terminate actual transport connections.
- The MCP client lifecycle tracker is separate from the STDIO-based tool execution implementation.

## 8. Project Scope

AURA is a demo and learning project, not a production-ready agent platform. Its architecture demonstrates individual AI, MCP, agent, and RAG capabilities while retaining clear implementation boundaries.
