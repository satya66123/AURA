# AURA – Testing Documentation

![Testing](https://img.shields.io/badge/Testing-Pytest-green)
![Latest Result](https://img.shields.io/badge/Latest%20Result-779%20Passed-brightgreen)
![Python](https://img.shields.io/badge/Python-3.11-blue)

## 1. Overview

AURA uses Pytest for automated testing. Testing is performed throughout development to verify individual components, integrations, and overall project behavior.

## 2. Testing Framework

| Item | Details |
|---|---|
| Framework | Pytest |
| Language | Python 3.11 |
| Environment | `.venv` |
| Test execution | `python -m pytest` |
| Test output | Terminal |

## 3. Run the Complete Test Suite

Open PowerShell in the AURA project directory:

```powershell
cd C:\Users\user\PycharmProjects\AURA
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Run all tests:

```powershell
python -m pytest -q
```

For verbose output:

```powershell
python -m pytest -v
```

## 4. Latest Full Test Result

**Date:** 17 December 2026

```text
779 passed in 30.81s
```

<badge color="success">779 tests passed</badge>

No test failures were reported in this run.

## 5. Testing Scope

The project test suite covers the implemented components across the development phases, including:

- Project foundation and configuration.
- AI provider and model integration.
- MCP server, discovery, and tool execution.
- Agent reasoning and workflow execution.
- Document processing and RAG functionality.
- Conversation persistence.
- Streamlit application components and supporting services.

## 6. Additional Testing Commands

Run a specific test directory:

```powershell
python -m pytest tests/unit -v
```

Run a specific test file:

```powershell
python -m pytest tests/unit/test_model_manager.py -v
```

Run with coverage, if `pytest-cov` is installed:

```powershell
python -m pytest --cov=aura --cov-report=term-missing
```

## 7. Testing Guidelines

1. Run relevant tests after implementing a component.
2. Run integration tests for the affected subphase.
3. Fix failures before proceeding.
4. Run the complete regression suite after completing a subphase.
5. Record the actual test result and execution time.
6. Do not mark a subphase complete until its required implementation and tests pass.

## 8. Testing Status

All five planned development phases have been completed. The latest recorded full regression run reports 779 passing tests in 30.81 seconds.

This result reflects the test run performed on 17 December 2026; it does not establish that tests were rerun after subsequent documentation changes.
