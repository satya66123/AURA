# AURA – Contributing Guidelines

<p align="center">

![Project](https://img.shields.io/badge/Project-AURA-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Testing](https://img.shields.io/badge/Testing-Pytest-green?logo=pytest)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA

---

## 1. Introduction

AURA is an AI learning and demonstration project focused on LLM integration, MCP, agentic workflows, and RAG.

These guidelines describe how to contribute changes while keeping the project consistent and maintainable.

## 2. Development Environment

Prerequisites:

- Python 3.11
- Git
- Ollama for local model demonstrations

Clone the repository:

```powershell
git clone https://github.com/satya66123/AURA.git
cd AURA
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## 3. Contribution Guidelines

Contributors should:

- Follow the existing project structure.
- Keep changes aligned with AURA's learning objectives.
- Avoid unnecessary dependencies and unrelated features.
- Reuse existing components where appropriate.
- Provide clear descriptions of changes.
- Document implementation limitations.
- Avoid committing generated runtime data.

## 4. Coding Guidelines

- Use clear and descriptive names.
- Keep functions focused on their responsibilities.
- Validate inputs.
- Handle errors appropriately.
- Follow existing project conventions.
- Add comments where they improve understanding.

## 5. Testing Requirements

Run focused tests for changed components:

```powershell
python -m pytest tests/unit/<test_file>.py -v
```

Run the complete test suite when appropriate:

```powershell
python -m pytest tests -v --tb=short
```

Report actual test results. Do not describe unexecuted tests as passed.

## 6. Git Contribution Workflow

```powershell
git status
git add .
git commit -m "Describe the change"
git push
```

Before committing, review staged files and ensure that `.env`, credentials, and private conversation data are excluded.

## 7. Documentation

When implementation changes affect project behaviour, update the relevant Markdown documentation.

Include:
- Feature description.
- Configuration requirements.
- Usage instructions.
- Test results.
- Known limitations.

## 8. Project Scope

AURA is a completed learning and demonstration roadmap. Further contributions should preserve its educational purpose and avoid representing it as a production-ready platform.

---

**Document Status:** Completed  
**Project:** AURA – AI Unified Reasoning Assistant