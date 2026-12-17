# AURA – Configuration Guide

<p align="center">

![Project](https://img.shields.io/badge/Project-AURA-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Providers](https://img.shields.io/badge/LLM-Multi--Provider-orange)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA

---

## 1. Overview

AURA uses configuration settings to manage AI providers, model selection, local services, and application storage.

Configuration is maintained through environment variables and the project's settings module.

## 2. Environment Configuration

Create a local `.env` file in the project root using `.env.example` as the reference.

```powershell
Copy-Item .env.example .env
```

Configure only the providers and services you intend to use.

**Important:** Never commit `.env` files, API keys, access tokens, or passwords to GitHub.

## 3. Supported AI Providers

| Provider | Purpose |
|---|---|
| Ollama | Local LLM execution |
| OpenAI | Cloud LLM integration |
| Anthropic | Cloud LLM integration |
| Gemini | Cloud LLM integration |

Provider credentials and settings should be configured according to the corresponding entries in `.env.example`.

## 4. Default Demonstration Models

| Purpose | Provider | Model |
|---|---|---|
| Chat and reasoning | Ollama | `qwen2.5:1.5b` |
| Text embeddings | Ollama | `nomic-embed-text:latest` |

The embedding model is separate from the chat model.

## 5. Ollama Configuration

Ensure Ollama is installed and running.

Pull the demonstration models:

```powershell
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text:latest
```

Check installed models:

```powershell
ollama list
```

## 6. Application Storage

AURA uses:

- JSON storage for conversation persistence.
- ChromaDB for vector-based knowledge storage.
- The configured application data directory for local data.

Conversation data is runtime information and should not be committed as project source code.

## 7. Configuration Reference

| Configuration area | Responsibility |
|---|---|
| `.env` | Local environment configuration |
| `.env.example` | Environment configuration reference |
| `aura/config/settings.py` | Application settings |
| Provider configuration | AI provider and model settings |
| Data directory | Local application storage |

For exact environment variable names and defaults, refer to the current `.env.example` and settings implementation.

---

**Document Status:** Completed  
**Project Status:** AURA – Completed