# AURA – AI Unified Reasoning Assistant

<p align="center">
  <strong>An MCP-Powered Agentic AI Learning and Demonstration Platform</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Project-Completed-brightgreen?style=for-the-badge" alt="Project Completed">
  <img src="https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11">
  <img src="https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/MCP-Integrated-purple?style=for-the-badge" alt="MCP Integrated">
  <img src="https://img.shields.io/badge/RAG-Implemented-orange?style=for-the-badge" alt="RAG Implemented">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Development-Complete-success" alt="Development Complete">
  <img src="https://img.shields.io/badge/Tests-779%20Passed-brightgreen" alt="779 Tests Passed">
  <img src="https://img.shields.io/badge/License-Not%20Specified-lightgrey" alt="License Not Specified">
</p>

---

## 1. Project Overview

**AURA (AI Unified Reasoning Assistant)** is a demo and learning project developed to understand and demonstrate how Large Language Models (LLMs), Model Context Protocol (MCP), AI agents, tool execution, multi-step workflows, and Retrieval-Augmented Generation (RAG) work together.

The project provides a Python-based Streamlit application and a collection of backend components for experimenting with agentic AI concepts.

**Project Status: COMPLETED**

## 2. Project Objectives

- Understand LLM architecture and multi-provider integration.
- Learn MCP architecture and communication.
- Develop custom MCP servers and tools.
- Implement MCP client and tool discovery.
- Understand AI agent reasoning and decision-making.
- Implement LLM-driven tool selection.
- Execute sequential, conditional, and multi-step workflows.
- Integrate knowledge ingestion and RAG retrieval.
- Demonstrate context-aware response generation and source attribution.
- Build and demonstrate a unified AI assistant interface.

## 3. Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python 3.11 |
| User Interface | Streamlit |
| Local LLM Runtime | Ollama |
| Cloud LLM Providers | OpenAI, Anthropic, Gemini |
| Default Chat Model | `qwen2.5:1.5b` |
| MCP Framework | MCP Python SDK |
| MCP Server | FastMCP |
| Document Extraction | pypdf |
| Embedding Runtime | Ollama |
| Default Embedding Model | `nomic-embed-text:latest` |
| Vector Database | ChromaDB |
| Data Storage | JSON |
| Testing | Pytest |
| Version Control | Git and GitHub |

## 4. Main Features

### 4.1 Multi-Provider LLM Integration
- Multiple AI provider support.
- Provider and model selection.
- Configurable default model.
- Local Ollama model integration.

### 4.2 MCP Fundamentals and Integration
- MCP client lifecycle.
- MCP server development.
- Tool, resource, and prompt registration.
- MCP capability discovery.
- Tool execution through STDIO communication.
- MCP execution result handling.

### 4.3 AI Agents and Tool Calling
- Agent reasoning and decision-making.
- Agent instructions and system prompts.
- LLM-based tool selection.
- Tool schema validation.
- MCP tool execution.
- Sequential tool workflows.
- Conditional tool workflows.
- Multi-step reasoning and execution.
- Conversation-aware agent workflows.

### 4.4 RAG and Knowledge Integration
- PDF, TXT, and Markdown knowledge ingestion.
- Text extraction and validation.
- Text cleaning and chunking.
- Embedding generation.
- Embedding model management.
- ChromaDB vector storage.
- Semantic retrieval.
- Metadata filtering and retrieval ranking.
- Context construction.
- Context-aware response generation.
- Source attribution.

### 4.5 Unified Assistant Interface
- Home page.
- Chat interface.
- Provider and model selection.
- New conversation creation.
- Conversation switching.
- Conversation history.
- Conversation deletion.
- MCP management interface.

## 5. Project Roadmap

The project was completed through five phases, with four subphases in each phase.

| Phase | Description | Status |
|---|---|---|
| Phase 0 | General Foundation | Completed |
| Phase 1 | MCP Fundamentals & Integration | Completed |
| Phase 2 | AI Agents & Tool Calling | Completed |
| Phase 3 | RAG & Knowledge Integration | Completed |
| Phase 4 | AURA Integration & Demonstration | Completed |

**Total roadmap: 5 phases, 20 subphases and 80 planned components.**

## 6. Project Structure

The following is a representative overview of the project structure.

```text
AURA/
│
├── app.py
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── aura/
│   ├── agents/
│   ├── config/
│   ├── llm/
│   ├── mcp/
│   ├── rag/
│   ├── storage/
│   ├── tools/
│   └── ui/
│
├── scripts/
│   ├── verify_mcp_discovery.py
│   ├── verify_mcp_execution.py
│   ├── verify_mcp_result_display.py
│   ├── verify_agent_tool_workflow.py
│   ├── verify_multi_step_agent_workflow.py
│   └── verify_rag_agent_workflow.py
│
├── tests/
│   └── unit/
│
├── docs/
│   ├── PHASE_0_PROGRESS.md
│   ├── PHASE_1_PROGRESS.md
│   ├── PHASE_2_PROGRESS.md
│   ├── PHASE_3_PROGRESS.md
│   └── PHASE_4_PROGRESS.md
│
└── data/
    └── conversations/
```

*This is a representative structure, not an exhaustive listing of every source and test file.*

## 7. Installation and Setup

### Prerequisites

- Python 3.11
- Git
- Ollama (for local LLM and embedding execution)

### Clone the repository

```powershell
git clone https://github.com/satya66123/AURA.git

cd AURA
```

### Create a virtual environment

```powershell
python -m venv .venv
```

### Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Configure environment variables

Create a local `.env` file using `.env.example` as a reference, and configure the required provider settings and credentials.

### Configure Ollama

Ensure Ollama is running and the required models are available.

```powershell
ollama pull qwen2.5:1.5b

ollama pull nomic-embed-text:latest
```

## 8. Run the Application

Start the Streamlit application:

```powershell
python -m streamlit run app.py
```

Open the local application in your browser:

```text
http://localhost:8501
```

## 9. Demonstration Scripts

AURA includes scripts for demonstrating important backend capabilities.

| Script | Demonstration |
|---|---|
| `verify_mcp_discovery.py` | MCP tool discovery |
| `verify_mcp_execution.py` | MCP tool execution |
| `verify_mcp_result_display.py` | MCP execution results |
| `verify_agent_tool_workflow.py` | LLM-driven tool selection and execution |
| `verify_multi_step_agent_workflow.py` | Multi-step agentic workflow |
| `verify_rag_agent_workflow.py` | RAG retrieval and response generation |

Run a demonstration as a Python module from the project root:

```powershell
python -m scripts.verify_mcp_discovery
```

Replace the module name with the required demonstration script.

## 10. Testing

The project uses Pytest for automated testing.

Run the complete test suite:

```powershell
python -m pytest tests -v --tb=short
```

### Final recorded regression result

<p align="center">
  <img src="https://img.shields.io/badge/Tests-779%20Passed-brightgreen?style=for-the-badge" alt="779 Passed">
  <img src="https://img.shields.io/badge/Failures-0-success?style=for-the-badge" alt="Zero Failures">
</p>

**Recorded result: 779 passed in 38.13 seconds.**

This is the recorded Phase 4.3 full regression result, not a claim of a new test run after the final documentation update.

## 11. Important Project Limitations

AURA is a learning and demonstration project. It is not intended to be a production-ready AI platform.

Known implementation boundaries include:

- The MCP management interface includes lifecycle state controls that do not themselves launch or terminate a real MCP transport.
- The application UI does not yet provide complete direct integration with every agent and RAG backend workflow.
- Some agent workflows use injected execution components and prompt-based JSON tool selection.
- Conversation history is stored locally using JSON.
- RAG response quality depends on document content, retrieval relevance, chunking, and context construction.
- Source attribution provides source information but does not independently verify every generated claim.

## 12. Learning Outcomes

Through AURA, the project demonstrates practical understanding of:

- LLM provider integration.
- MCP architecture and communication.
- Custom MCP server development.
- Tool discovery and execution.
- Agent reasoning and decision-making.
- LLM-driven tool selection.
- Multi-step agentic workflows.
- Conversation-aware execution.
- Knowledge ingestion and embeddings.
- Vector databases and semantic retrieval.
- RAG pipeline construction.
- Streamlit application development.
- Pytest-based testing and validation.

## 13. Documentation

Detailed development progress is available in:

- `docs/PHASE_0_PROGRESS.md`
- `docs/PHASE_1_PROGRESS.md`
- `docs/PHASE_2_PROGRESS.md`
- `docs/PHASE_3_PROGRESS.md`
- `docs/PHASE_4_PROGRESS.md`

## 14. Repository

GitHub: https://github.com/satya66123/AURA

---

<p align="center">
  <strong>AURA – AI Unified Reasoning Assistant</strong>
  <br>
  <strong>PROJECT COMPLETED</strong>
  <br>
  Built as an Agentic AI learning and demonstration project.
</p>