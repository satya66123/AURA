# AURA – Project Structure

<p align="center">

![Project](https://img.shields.io/badge/Project-AURA-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Architecture](https://img.shields.io/badge/Architecture-Modular-purple)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA

---

## 1. Overview

AURA uses a modular Python project structure to organize the Streamlit application, LLM providers, MCP components, agent workflows, knowledge retrieval, storage, tests, and demonstration scripts.

## 2. High-Level Directory Structure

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
│   ├── application.py
│   ├── config/
│   ├── knowledge/
│   ├── mcp/
│   ├── providers/
│   ├── storage/
│   ├── tools/
│   └── ui/
│
├── data/
│   └── conversations/
│
├── docs/
│
├── scripts/
│
└── tests/
    └── unit/
```

*This is a high-level overview; consult the repository for the exact current file and directory listing.*

## 3. Main Components

| Directory / File | Responsibility |
|---|---|
| `app.py` | Application entry point |
| `aura/application.py` | Streamlit application initialization and navigation |
| `aura/agents/` | Agent reasoning and workflow components |
| `aura/config/` | Application configuration |
| `aura/knowledge/` | Knowledge ingestion and retrieval |
| `aura/mcp/` | MCP client, server, discovery, and execution |
| `aura/providers/` | LLM provider integrations |
| `aura/storage/` | Local storage utilities |
| `aura/tools/` | Tool schemas, selection, and results |
| `aura/ui/` | Streamlit user interface |
| `data/` | Local runtime data |
| `docs/` | Project documentation |
| `scripts/` | Demonstration scripts |
| `tests/` | Automated tests |

## 4. Application Entry Point

The root `app.py` delegates application startup to:

```python
from aura.application import main

if __name__ == "__main__":
    main()
```

## 5. Storage

AURA uses:
- JSON files for conversation persistence.
- ChromaDB for vector-based knowledge storage.

Runtime conversation data should remain outside Git commits.

## 6. Testing

Automated tests are maintained under `tests/` and executed using Pytest.

Recorded Phase 4.3 regression result:

![Tests](https://img.shields.io/badge/Tests-779%20Passed-brightgreen)

---

**Document Status:** Completed  
**Project:** AURA – AI Unified Reasoning Assistant