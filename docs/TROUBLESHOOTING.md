# AURA – Troubleshooting Guide

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Framework](https://img.shields.io/badge/Framework-Streamlit-red)
![Project](https://img.shields.io/badge/Project-AURA-purple)

This guide covers common development and runtime issues when setting up and using AURA.

## 1. Virtual Environment Issues

**Problem:** The virtual environment cannot be activated.

In Windows PowerShell, run:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, use an appropriate execution policy for your environment or activate the environment through PyCharm.

## 2. Missing Python Packages

**Problem:** Import errors or missing module errors.

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

Verify the active Python environment:

```powershell
python --version
python -m pip --version
```

## 3. Streamlit Application Does Not Start

**Problem:** The application fails to launch.

Run the application from the project root:

```powershell
streamlit run app.py
```

Check that the required dependencies are installed and that the terminal is using the project's virtual environment.

## 4. Ollama Connection or Model Issues

**Problem:** A local Ollama model cannot respond.

Check that Ollama is installed and running:

```powershell
ollama list
```

Check the configured model:

```powershell
ollama run qwen2.5:1.5b
```

AURA's configured default chat model is `qwen2.5:1.5b`. Confirm that the selected model is available locally.

## 5. Cloud Provider API Errors

**Problem:** OpenAI, Anthropic, or Gemini requests fail.

Check the following:

- The correct API key is configured.
- The key has not expired or been revoked.
- The selected model is available to the account.
- The account has sufficient quota or credits.
- Network connectivity is working.

Never share API keys in screenshots, logs, or public repositories.

## 6. MCP Tool Execution Issues

**Problem:** MCP tools cannot be discovered or executed.

Check:

- The MCP server configuration.
- The server startup command.
- STDIO transport configuration.
- Python dependencies and environment.
- Tool names and input arguments.

The default tools are `add_numbers` and `greet_user`.

## 7. ChromaDB and RAG Issues

**Problem:** Knowledge retrieval does not return expected results.

Check:

- Whether the documents were processed successfully.
- Whether text extraction produced content.
- Whether embeddings were generated.
- Whether the expected vector collection is available.
- Whether the retrieval query is relevant to the indexed content.

## 8. Run Tests to Identify Problems

Run the complete test suite:

```powershell
python -m pytest -q
```

Run a specific test file:

```powershell
python -m pytest tests/unit/test_model_manager.py -v
```

## 9. Getting Help

If an issue continues:

1. Read the terminal error message.
2. Identify the affected component.
3. Check configuration and dependencies.
4. Reproduce the issue.
5. Run the relevant tests.
6. Review the project source code before changing implementation.

**Note:** AURA is a learning and demonstration project. Some management interface controls display application state rather than controlling a live MCP transport connection.
