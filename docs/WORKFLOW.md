# AURA – Development Workflow

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Workflow](https://img.shields.io/badge/Workflow-Sequential-purple)
![Testing](https://img.shields.io/badge/Testing-Pytest-green)

## 1. Overview

AURA follows a structured, sequential development workflow. Each phase is divided into four subphases, with four planned components in every subphase.

**Roadmap:** 5 phases × 4 subphases × 4 components = 80 planned components.

## 2. Development Lifecycle

```text
Planning
   |
   v
Subphase Selection
   |
   v
Component Implementation
   |
   v
Unit Testing
   |
   v
Integration Testing
   |
   v
Full Regression Testing
   |
   v
Documentation
   |
   v
Subphase Completion
   |
   v
Next Subphase
```

## 3. Implementation Workflow

For each subphase:

1. Review the planned requirements and components.
2. Implement all four planned components.
3. Write and execute unit tests.
4. Perform integration testing.
5. Run the relevant full regression test suite.
6. Fix identified failures.
7. Document implementation and test results.
8. Mark the subphase complete only after successful verification.

## 4. Technology Workflow

| Area | Technology |
|---|---|
| Development | Python 3.11 |
| Interface | Streamlit |
| AI providers | Ollama, OpenAI, Anthropic, Gemini |
| MCP | MCP Python SDK, FastMCP |
| Knowledge retrieval | ChromaDB |
| Document processing | pypdf |
| Persistence | JSON |
| Testing | Pytest |
| Version control | Git |

## 5. Project Phases

| Phase | Name | Status |
|---|---|---|
| Phase 0 | General Foundation | Completed |
| Phase 1 | MCP Fundamentals & Integration | Completed |
| Phase 2 | AI Agents & Tool Calling | Completed |
| Phase 3 | RAG & Knowledge Integration | Completed |
| Phase 4 | AURA Integration & Demonstration | Completed |

## 6. Quality Assurance

- Maintain a working project environment.
- Test individual components before integration.
- Verify interactions between connected components.
- Run regression tests after completing each subphase.
- Record actual test results.
- Avoid marking incomplete functionality as implemented.

## 7. Current Project Verification

Latest recorded full regression test:

```text
779 passed in 30.81s
```

## 8. Completion

All five planned phases have been completed. The project has moved into documentation and final verification.
