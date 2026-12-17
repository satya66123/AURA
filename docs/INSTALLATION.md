# AURA – Installation Guide

<p align="center">

![Project](https://img.shields.io/badge/Project-AURA-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Application-FF4B4B?logo=streamlit)

</p>

**Project:** AURA – AI Unified Reasoning Assistant  
**Repository:** https://github.com/satya66123/AURA

---

## 1. Prerequisites

Install the following software:

- Python 3.11.
- Git.
- Ollama for local LLM and embedding demonstrations.

## 2. Clone the Repository

Open PowerShell:

```powershell
git clone https://github.com/satya66123/AURA.git

cd AURA
```

## 3. Create a Virtual Environment

```powershell
python -m venv .venv
```

## 4. Activate the Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, use the environment's Python executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 5. Install Dependencies

```powershell
python -m pip install --upgrade pip

python -m pip install -r requirements.txt
```

## 6. Configure Environment Variables

Create `.env` from `.env.example`:

```powershell
Copy-Item .env.example .env
```

Configure the required provider credentials and settings in `.env`.

Do not commit this file to GitHub.

## 7. Configure Ollama

Ensure Ollama is installed and running.

Download the demonstration chat model:

```powershell
ollama pull qwen2.5:1.5b
```

Download the embedding model:

```powershell
ollama pull nomic-embed-text:latest
```

Verify installed models:

```powershell
ollama list
```

## 8. Launch AURA

From the project root:

```powershell
python -m streamlit run app.py
```

Open the application:

```text
http://localhost:8501
```

## 9. Run Automated Tests

```powershell
python -m pytest tests -v --tb=short
```

The recorded final regression result is 779 passed in 38.13 seconds.

## 10. Important Notes

- Cloud provider usage requires valid credentials and may incur charges.
- Local Ollama demonstrations require the Ollama service and downloaded models.
- Exact environment variable names should be checked in `.env.example`.
- AURA is a learning and demonstration project, not a production deployment package.

---

**Installation Documentation:** Completed  
**Project:** AURA – AI Unified Reasoning Assistant