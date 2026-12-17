# AURA – User Guide

![Python](https://img.shields.io/badge/Python-3.11-blue)
![UI](https://img.shields.io/badge/Interface-Streamlit-red)
![Project](https://img.shields.io/badge/Project-AURA-purple)

## 1. Introduction

AURA (AI Unified Reasoning Assistant) is a local AI learning and demonstration application for exploring AI providers, chat interactions, MCP capabilities, agent workflows, and RAG concepts.

## 2. Start the Application

Open PowerShell in the project directory:

```powershell
cd C:\Users\user\PycharmProjects\AURA
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start Streamlit:

```powershell
streamlit run app.py
```

Open the local application in your browser:

`http://localhost:8501`

## 3. Home Page

The Home page introduces AURA and displays project information, including its current development phase and project status.

## 4. Chat Page

The Chat page provides an interface for interacting with a selected AI provider.

### Available actions

1. Open the Chat page from the sidebar.
2. Select an AI provider.
3. Select an available model.
4. Enter a message in the chat input.
5. Submit the message.
6. Read the AI-generated response.

The configured default local chat model is `qwen2.5:1.5b` through Ollama.

## 5. Conversation Management

The Chat page supports conversation management features:

- Start a new conversation.
- View conversation history.
- Switch between saved conversations.
- View messages in the selected conversation.
- Delete a conversation.

Conversation data is persisted locally using JSON storage.

## 6. MCP Management Page

The MCP Management page displays information about AURA's MCP client, server, capabilities, connection state, communication lifecycle, and session.

### Registered tools

| Tool | Description |
|---|---|
| `add_numbers` | Adds two numbers and returns their sum. |
| `greet_user` | Generates a greeting for a user. |

The page also displays registered resources and prompts.

**Important:** The management page's lifecycle and connection controls update state trackers. They do not establish or terminate actual MCP transport processes. Actual STDIO tool discovery and execution are implemented separately in the backend.

## 7. AI Providers

AURA supports provider options including:

- Ollama
- OpenAI
- Anthropic
- Gemini

Cloud providers require valid credentials and model availability. Ollama requires the selected model to be installed locally.

## 8. Agent and RAG Demonstrations

AURA includes backend demonstrations of:

- Structured agent reasoning.
- Tool selection.
- Sequential and conditional workflows.
- Multi-step tool execution.
- Document processing and knowledge retrieval.
- Context-aware reasoning using retrieved information.

These backend demonstrations are not fully integrated into the Streamlit chat interface.

## 9. Stop the Application

Return to the terminal running Streamlit and press:

```text
Ctrl + C
```

## 10. Project Scope

AURA is intended for learning and demonstration. It is not a production-ready AI assistant or a fully integrated agent platform.
