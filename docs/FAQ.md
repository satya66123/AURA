# AURA – Frequently Asked Questions

<p align="center">

![Project](https://img.shields.io/badge/Project-AURA-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![MCP](https://img.shields.io/badge/MCP-Integrated-purple)
![RAG](https://img.shields.io/badge/RAG-Implemented-orange)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA

---

## 1. General Questions

### What is AURA?

AURA (AI Unified Reasoning Assistant) is a Python-based AI learning and demonstration platform focused on LLMs, Model Context Protocol (MCP), agentic workflows, and Retrieval-Augmented Generation (RAG).

### What is the main objective of AURA?

To understand and demonstrate how LLMs reason, select and execute tools, coordinate multi-step tasks, and retrieve external knowledge.

### Is AURA production-ready?

No. AURA is a learning and demonstration project.

## 2. Technology Questions

### Which programming language is used?

Python 3.11.

### Which user interface framework is used?

Streamlit.

### Which AI providers are supported?

- Ollama
- OpenAI
- Anthropic
- Gemini

### Which local chat model was used in the demonstrations?

`qwen2.5:1.5b` through Ollama.

### Which embedding model was used?

`nomic-embed-text:latest` through Ollama.

## 3. MCP Questions

### What is MCP?

Model Context Protocol is a protocol for connecting AI applications with external tools and other server capabilities.

### Does AURA implement MCP?

Yes. AURA includes MCP client/server components, capability registration, tool discovery, and STDIO tool execution.

### Which MCP tools are demonstrated?

- `add_numbers`
- `greet_user`

### Does the MCP Management page establish a real transport connection?

Its lifecycle controls track state; they do not independently launch or terminate real MCP transport processes.

## 4. Agent Questions

### Which agent capabilities are implemented?

- LLM reasoning.
- Structured decision parsing.
- LLM-driven tool selection.
- Sequential execution.
- Conditional execution.
- Multi-step workflows.
- Conversation-aware workflows.

### Does AURA use native provider function calling for every tool-selection workflow?

No. The demonstrated tool-selection path uses structured prompts and JSON parsing.

## 5. RAG Questions

### What does RAG mean?

Retrieval-Augmented Generation. It retrieves relevant information from a knowledge collection and supplies that context to an LLM.

### Which vector database is used?

ChromaDB.

### Does source attribution guarantee factual correctness?

No. It identifies source information but does not independently verify every generated claim.

## 6. Testing Questions

### What was the recorded final regression result?

**779 passed, 0 failed, in 38.13 seconds.**

### How do I run the tests?

```powershell
python -m pytest tests -v --tb=short
```

---

**Document Status:** Completed  
**Project:** AURA – AI Unified Reasoning Assistant