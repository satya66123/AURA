# AURA – AI Unified Reasoning Assistant

<p align="center">
  <img src="docs/screenshots/aurapic.png" alt="AURA v1.0 - AI Unified Reasoning Assistant" width="100%">
</p>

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
  <img src="https://img.shields.io/badge/Version-1.0.0-blue?style=for-the-badge" alt="Version 1.0.0">
  <img src="https://img.shields.io/badge/Development-Complete-success" alt="Development Complete">
  <img src="https://img.shields.io/badge/Tests-779%20Passed-brightgreen" alt="779 Tests Passed">
  <img src="https://img.shields.io/badge/License-Not%20Specified-lightgrey" alt="License Not Specified">
</p>

---

## 📑 Table of Contents

1. [Project Overview](#1-project-overview)
2. [Project Objectives](#2-project-objectives)
3. [Technology Stack](#3-technology-stack)
4. [Main Features](#4-main-features)
5. [Project Roadmap](#5-project-roadmap)
6. [Project Structure](#6-project-structure)
7. [Installation and Setup](#7-installation-and-setup)
8. [Run the Application](#8-run-the-application)
9. [Demonstration Scripts](#9-demonstration-scripts)
10. [Testing](#10-testing)
11. [Application Screenshots](#11-application-screenshots)
12. [Release Notes](#12-release-notes)
13. [Future Development](#13-future-development)
14. [Known Limitations](#14-known-limitations)
15. [Learning Outcomes](#15-learning-outcomes)
16. [Documentation](#16-documentation)
17. [Repository](#17-repository)

---

## 1. Project Overview

**AURA (AI Unified Reasoning Assistant)** is a demonstration and learning project developed to understand and demonstrate how Large Language Models (LLMs), Model Context Protocol (MCP), AI agents, tool execution, multi-step workflows, and Retrieval-Augmented Generation (RAG) work together.

The project provides a Python-based Streamlit application and backend components for experimenting with modern agentic AI concepts.

**Project Status: COMPLETED**

**Current Version: v1.0.0**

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
- Centralized LLM service and provider management.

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
│   ├── PHASE_4_PROGRESS.md
│   ├── PHASES_COMPLETED.md
│   ├── RELEASE_NOTES.md
│   ├── SCREENSHOTS.md
│   └── screenshots/
│       ├── home.png
│       ├── chat.png
│       ├── chatsampleoutput.png
│       ├── mcp.png
│       ├── mcpservermanagement.png
│       ├── mcpconection.png
│       ├── mcpcontrolls.png
│       ├── mcpsesion.png
│       ├── mcpregsources.png
│       ├── mcptools.png
│       └── mcpcontrols.png
│
└── data/
    └── conversations/
```

*This is a representative structure, not an exhaustive listing of every source and test file. Verify that the listed files exist in the repository before publishing.*

## 7. Installation and Setup

### Prerequisites

- Python 3.11
- Git
- Ollama (for local LLM and embedding execution)

### Clone the Repository

```powershell
git clone https://github.com/satya66123/AURA.git

cd AURA
```

### Create a Virtual Environment

```powershell
python -m venv .venv
```

### Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Configure Environment Variables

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

Open the application:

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

### Final Recorded Regression Result

<p align="center">
  <img src="https://img.shields.io/badge/Tests-779%20Passed-brightgreen?style=for-the-badge" alt="779 Passed">
  <img src="https://img.shields.io/badge/Failures-0-success?style=for-the-badge" alt="Zero Failures">
</p>

**Recorded Phase 4.3 regression result: 779 passed in 38.13 seconds.**

This is the recorded full regression result, not a claim of a new test run after the final documentation update.

## 11. Application Screenshots

The following screenshots provide a visual overview of the AURA application.

### 11.1 Home Dashboard

![AURA Home](docs/screenshots/home.png)

### 11.2 AI Chat Interface

![AURA Chat](docs/screenshots/chat.png)

### 11.3 Chat Sample Output

![AURA Chat Sample Output](docs/screenshots/chatsampleoutput.png)

### 11.4 MCP Interface

![AURA MCP Interface](docs/screenshots/mcp.png)

### 11.5 MCP Server Management

![MCP Server Management](docs/screenshots/mcpservermanagement.png)

### 11.6 MCP Connection

![MCP Connection](docs/screenshots/mcpconection.png)

### 11.7 MCP Controls

![MCP Controls](docs/screenshots/mcpcontrols.png)

### 11.8 MCP Session

![MCP Session](docs/screenshots/mcpsesion.png)

### 11.9 MCP Resources

![MCP Resources](docs/screenshots/mcpregsources.png)

### 11.10 MCP Tools

![MCP Tools](docs/screenshots/mcptools.png)

For the complete screenshot index and additional descriptions, see **[docs/SCREENSHOTS.md](docs/SCREENSHOTS.md)**.

*GitHub renders these images using their repository-relative paths. Keep the image files in `docs/screenshots/` for the gallery to work.*

## 12. Release Notes

### AURA v1.0.0 – Initial Release

**Release Date:** December 17, 2026

**Release Status:** Initial Release

AURA v1.0.0 marks the completion of the original five-phase development roadmap.

#### Highlights

- Multi-provider LLM integration.
- MCP client and custom MCP server development.
- MCP tool, resource, and prompt registration.
- STDIO-based MCP tool discovery and execution.
- AI agent reasoning and decision-making components.
- LLM-driven tool selection.
- Sequential, conditional, and multi-step workflows.
- Document ingestion and processing.
- Ollama-based embedding generation.
- ChromaDB vector storage and retrieval.
- RAG context construction and response generation.
- Streamlit-based assistant interface.
- Conversation management and JSON persistence.
- Automated unit, integration, and regression testing.

#### Release Completion

| Milestone | Status |
|---|---|
| Phase 0 – General Foundation | Completed |
| Phase 1 – MCP Fundamentals & Integration | Completed |
| Phase 2 – AI Agents & Tool Calling | Completed |
| Phase 3 – RAG & Knowledge Integration | Completed |
| Phase 4 – Integration & Demonstration | Completed |
| Full regression milestone | 779 tests passed |

#### Known Limitations

- AURA is a learning and demonstration project, not a production-ready platform.
- MCP management interface controls do not independently launch or terminate real MCP transports.
- Agent and RAG backend capabilities are not fully integrated into every Streamlit chat interaction.
- Some agent workflows use injected execution components and prompt-based JSON tool selection.
- Conversation history is stored locally using JSON.
- RAG source attribution does not independently verify every generated claim.

For detailed release information, see **[docs/RELEASE_NOTES.md](docs/RELEASE_NOTES.md)**.

## 13. Future Development

The following are proposed development directions, not features included in v1.0.0 or guaranteed release commitments.

### Planned v1.1 – Integration & Enhancements

- Deeper integration of agent workflows into the Streamlit chat interface.
- Improved MCP connection and lifecycle management.
- Enhanced conversation context and memory handling.
- Better workflow execution reporting.
- Improved RAG response quality and source attribution.
- Expanded automated testing and CI reliability.

### Planned v1.2 – Advanced Agent Capabilities

- More sophisticated multi-agent coordination.
- Advanced planning and reasoning workflows.
- Improved tool selection and execution strategies.
- Expanded MCP tools, resources, and prompt integrations.
- Enhanced knowledge retrieval and document processing.
- Improved workflow observability and execution history.

### Long-Term Vision – AURA v2.0

- More deeply unified LLM, MCP, agent, and RAG architecture.
- Persistent and configurable agent memory.
- Advanced multi-agent orchestration.
- Extensible tool and integration ecosystem.
- Improved security, scalability, and deployment capabilities.
- More comprehensive evaluation and monitoring.

## 14. Known Limitations

AURA is a learning and demonstration project. It is not intended to be a production-ready AI platform.

Known implementation boundaries include:

- The MCP management interface includes lifecycle state controls that do not themselves launch or terminate a real MCP transport.
- The application UI does not yet provide complete direct integration with every agent and RAG backend workflow.
- Some agent workflows use injected execution components and prompt-based JSON tool selection.
- Conversation history is stored locally using JSON.
- RAG response quality depends on document content, retrieval relevance, chunking, and context construction.
- Source attribution provides source information but does not independently verify every generated claim.

## 15. Learning Outcomes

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

## 16. Documentation

Detailed project documentation is available in the `docs/` directory.

| Document | Description |
|---|---|
| [PHASE_0_PROGRESS.md](docs/PHASE_0_PROGRESS.md) | General Foundation |
| [PHASE_1_PROGRESS.md](docs/PHASE_1_PROGRESS.md) | MCP Fundamentals & Integration |
| [PHASE_2_PROGRESS.md](docs/PHASE_2_PROGRESS.md) | AI Agents & Tool Calling |
| [PHASE_3_PROGRESS.md](docs/PHASE_3_PROGRESS.md) | RAG & Knowledge Integration |
| [PHASE_4_PROGRESS.md](docs/PHASE_4_PROGRESS.md) | Integration & Demonstration |
| [PHASES_COMPLETED.md](docs/PHASES_COMPLETED.md) | Combined phase completion record |
| [RELEASE_NOTES.md](docs/RELEASE_NOTES.md) | Version history and release information |
| [SCREENSHOTS.md](docs/SCREENSHOTS.md) | Application screenshot index |

## 17. Repository

**GitHub Repository:**  
https://github.com/satya66123/AURA

**Current Release:**  
[AURA v1.0](https://github.com/satya66123/AURA/releases/tag/v1.0)

---

<p align="center">
  <strong>AURA – AI Unified Reasoning Assistant</strong>
  <br>
  <strong>VERSION 1.0.0 – PROJECT COMPLETED</strong>
  <br>
  Built as an Agentic AI learning and demonstration project.
</p>