# Backend

FastAPI backend for the local PDF RAG Assistant.

## Run Locally

From the repository root:

```powershell
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## Test

```powershell
pytest
```
