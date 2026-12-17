# AURA – LLM Provider Guide

<p align="center">

![Project](https://img.shields.io/badge/Project-AURA-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)
![LLM](https://img.shields.io/badge/LLM-Multi--Provider-orange)
![Ollama](https://img.shields.io/badge/Local%20LLM-Ollama-black?logo=ollama)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA

---

## 1. Overview

AURA supports multiple LLM provider integrations through its provider layer.

The application allows users to select an available provider and model through the Streamlit Chat interface.

## 2. Supported Providers

| Provider | Execution Type | Purpose |
|---|---|---|
| Ollama | Local | Local LLM inference |
| OpenAI | Cloud | LLM generation |
| Anthropic | Cloud | LLM generation |
| Gemini | Cloud | LLM generation |

Availability depends on the provider configuration, installed dependencies, credentials, and available models.

## 3. Provider Architecture

The provider layer is organized around:

- `LLMService`
- `ProviderFactory`
- Provider-specific implementations
- Model configuration and selection

The `LLMService.generate_response(provider_name, model_name, prompt)` interface delegates generation to the selected provider.

## 4. Demonstration Models

| Purpose | Provider | Model |
|---|---|---|
| Default local chat | Ollama | `qwen2.5:1.5b` |
| Local embeddings | Ollama | `nomic-embed-text:latest` |

The embedding model is used for knowledge processing and is separate from the chat model.

## 5. Ollama Setup

Ensure Ollama is installed and running.

Pull the default demonstration models:

```powershell
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text:latest
```

Verify availability:

```powershell
ollama list
```

## 6. Cloud Provider Configuration

For OpenAI, Anthropic, and Gemini:

1. Configure the required credentials in `.env`.
2. Follow the variable names in `.env.example`.
3. Ensure the relevant provider dependencies are installed.
4. Select an available model in the application.

Never commit credentials or private configuration files.

## 7. Provider Selection in AURA

The Chat interface provides provider and model selection.

The selected configuration is passed through the LLM service to the appropriate provider implementation.

## 8. Important Notes

- Provider availability depends on valid configuration and service availability.
- Cloud API usage may incur charges.
- Local Ollama execution requires the Ollama service and downloaded models.
- Provider-specific behaviour and model capabilities may differ.

---

**Document Status:** Completed  
**Project:** AURA – AI Unified Reasoning Assistant