# AURA – API Documentation

<p align="center">

![Project Status](https://img.shields.io/badge/Project-Completed-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![MCP](https://img.shields.io/badge/Protocol-MCP-purple)
![LLM](https://img.shields.io/badge/AI-Multi--Provider-orange)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA  
**Documentation:** Internal API and component reference

---

## 1. Overview

AURA provides Python-based interfaces for LLM interaction, AI agent reasoning, MCP communication, tool execution, and RAG-based knowledge retrieval.

This document summarizes the main internal interfaces and their responsibilities.

## 2. Application Interface

| Entry point | Description |
|---|---|
| `app.py` | Starts the Streamlit application |
| `aura.application.main()` | Configures and launches the application pages |
| `render_chat_page()` | Renders the chat interface |
| `render_mcp_management_page()` | Renders the MCP management interface |

**Application startup:**

```powershell
python -m streamlit run app.py
```

## 3. LLM Service Interface

**Module:** `aura/providers/llm_service.py`

Main interface:

```python
LLMService.generate_response(
    provider_name,
    model_name,
    prompt
)
```

Responsibilities:
- Select the configured provider.
- Generate an LLM response.
- Return the generated text.
- Handle provider-level errors.

Supported provider integrations:
- Ollama
- OpenAI
- Anthropic
- Gemini

## 4. AI Agent Interfaces

**Module:** `aura/agents/agent.py`

The `AIAgent` coordinates agent-related components through dependency injection.

Important methods include:

| Method | Responsibility |
|---|---|
| `connect_mcp_client()` | Connects the agent to its MCP client dependency |
| `execute_request()` | Handles an agent request |
| `retrieve_knowledge()` | Retrieves relevant knowledge |
| `reason_with_knowledge()` | Performs reasoning with retrieved context |
| `generate_context_aware_response()` | Generates a response with knowledge context |
| `execute_sequential_request()` | Executes sequential tool workflows |
| `execute_conditional_request()` | Executes condition-based workflows |
| `execute_multi_step_request()` | Plans and executes multi-step workflows |
| `get_status()` | Returns agent status information |

## 5. MCP Interfaces

**Main module:** `aura/mcp/`

| Component | Responsibility |
|---|---|
| `MCPClient` | Client lifecycle management |
| `AURAMCPServer` | FastMCP server management |
| `MCPToolDiscovery` | Discovers MCP tools |
| `MCPToolExecutor` | Executes MCP tools through STDIO |
| `MCPCapabilityRegistry` | Manages tool, resource, and prompt capabilities |

### Demonstration tools

| Tool | Parameters | Purpose |
|---|---|---|
| `add_numbers` | `a`, `b` | Adds two numbers |
| `greet_user` | `name` | Generates a greeting |

## 6. Agent Reasoning and Tool Selection

| Component | Module | Responsibility |
|---|---|---|
| `AgentReasoner` | `aura/agents/reasoning.py` | LLM-based reasoning and decision parsing |
| `LLMToolSelector` | `aura/agents/llm_tool_selector.py` | Selects tools using LLM-generated structured responses |
| `MultiStepReasoner` | `aura/agents/multi_step_reasoning.py` | Creates and validates multi-step execution plans |
| `SequentialToolWorkflow` | `aura/agents/sequential_workflow.py` | Executes tools sequentially |
| `ConditionalToolWorkflow` | `aura/agents/conditional_workflow.py` | Executes tools according to conditions |
| `MCPToolWorkflow` | `aura/agents/mcp_tool_workflow.py` | Coordinates MCP tool execution |

## 7. RAG Interfaces

AURA's knowledge pipeline provides the following capabilities:

- Document ingestion and text extraction.
- Text cleaning and chunking.
- Embedding generation.
- Vector storage using ChromaDB.
- Semantic knowledge retrieval.
- Metadata filtering and retrieval ranking.
- Context construction.
- Context-aware response generation and source attribution.

The exact method signatures are defined in the corresponding modules under `aura/knowledge/` and `aura/agents/`.

## 8. Demonstration Scripts

| Script | Purpose |
|---|---|
| `verify_mcp_discovery.py` | Demonstrates MCP tool discovery |
| `verify_mcp_execution.py` | Demonstrates MCP tool execution |
| `verify_mcp_result_display.py` | Displays MCP execution results |
| `verify_agent_tool_workflow.py` | Demonstrates LLM-driven tool selection |
| `verify_multi_step_agent_workflow.py` | Demonstrates multi-step agent execution |
| `verify_rag_agent_workflow.py` | Demonstrates RAG agent retrieval |

## 9. Important Notes

- AURA is a Python application, not a documented public REST API service.
- MCP communication is demonstrated using the MCP Python SDK and STDIO transport.
- Some agent and RAG interfaces are backend capabilities rather than direct Streamlit UI endpoints.
- Refer to the Python source for exact parameters, validation, and return types.

---

**Document Status:** Completed  
**Project Status:** AURA – AI Unified Reasoning Assistant