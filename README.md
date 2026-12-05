# Enterprise Agentic RAG

A FastAPI and Streamlit application for retrieval-augmented generation using LangGraph and NVIDIA NeMo Guardrails.

## Setup

```powershell
uv sync --extra dev
```

## Run

```powershell
uv run uvicorn app.main:app --reload
uv run streamlit run ui/app.py
```
