# PDF RAG Assistant

A local-first PDF assistant built with Python, FastAPI, Streamlit, SQLite, and optional Ollama support.

Upload a PDF, let the app extract and index its text, then ask questions or generate a document reading with sources. The project is designed as a portfolio piece for learning Python backend architecture, document processing, retrieval-augmented generation, and local AI workflows.

## What It Does

- Uploads local PDF files through a Streamlit interface.
- Extracts readable text with PyMuPDF.
- Cleans noisy PDF text and removes broken characters where possible.
- Splits documents into searchable chunks.
- Stores document metadata and chunks in SQLite.
- Retrieves relevant chunks for each question.
- Answers in English with source snippets.
- Generates an English summary and document reading.
- Uses Ollama with `llama3.2` when available.
- Falls back to a simple local answer engine when Ollama is not running.

## Privacy Model

This project is intended to run locally on your machine.

- Uploaded PDFs are stored only in the local `uploads/` folder.
- The SQLite database is stored locally as `app.db`.
- `uploads/`, `app.db`, logs, caches, and virtual environments are ignored by Git.
- No hosted API key is required.
- No document data is sent to a hosted LLM provider by this app.
- If Ollama is enabled, document text is sent only to your local Ollama server at `127.0.0.1:11434`.

## Tech Stack

- Python 3.12+
- FastAPI
- Uvicorn
- Streamlit
- SQLAlchemy
- SQLite
- PyMuPDF
- Requests
- Pytest
- Ollama with `llama3.2` for better local answers

## Project Structure

```text
pdf-rag-assistant/
  backend/
    app/
      api/
      core/
      db/
      models/
      schemas/
      services/
    tests/
  frontend/
    app.py
  docs/
    architecture.md
    planning.md
    roadmap.md
  scripts/
    start-local.ps1
    stop-local.ps1
  .env.example
  .gitignore
  pyproject.toml
  README.md
```

## Requirements

- Python 3.12 or newer
- PowerShell on Windows
- Ollama, optional but recommended

## Setup

Clone the repository:

```bash
git clone https://github.com/thomas-franca/pdf-rag-AI.git
cd pdf-rag-AI
```

Create and activate a virtual environment on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -e .[dev]
```

Copy the example environment file if you want to customize settings:

```powershell
Copy-Item .env.example .env
```

The default values are already prepared for local development.

## Run Locally

Start the backend and frontend together:

```powershell
.\scripts\start-local.ps1
```

Open the app:

```text
http://127.0.0.1:8501
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

Stop local services:

```powershell
.\scripts\stop-local.ps1
```

## Manual Run

Backend:

```powershell
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

Frontend, in a second terminal:

```powershell
streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
```

## Ollama and Llama 3.2

The app works without Ollama, but the answers will be basic. For stronger summaries and more natural responses, install Ollama and pull Llama 3.2:

```powershell
ollama pull llama3.2
```

Start Ollama:

```powershell
ollama serve
```

The backend checks Ollama at:

```text
http://127.0.0.1:11434
```

If Ollama is available, the app sends the retrieved document context to `llama3.2` and asks it to produce English answers grounded in the uploaded PDF. If Ollama is not available, the app keeps running with its local fallback.

Useful environment variables:

```text
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2
OLLAMA_TIMEOUT_SECONDS=120
OLLAMA_MAX_CONTEXT_CHARS=12000
```

## API Endpoints

- `GET /health`
- `GET /health/ollama`
- `POST /documents/upload`
- `GET /documents`
- `GET /documents/{document_id}`
- `POST /documents/{document_id}/read`
- `POST /chat/ask`

## Tests

Run the test suite:

```powershell
pytest
```

To avoid creating pytest cache files:

```powershell
pytest -p no:cacheprovider
```

## GitHub Notes

Before publishing the repository, keep these files and folders out of Git:

- `.venv/`
- `.env`
- `app.db`
- `uploads/`
- `logs/`
- `.tmp/`
- `__pycache__/`
- `.pytest_cache/`

They are already listed in `.gitignore`.

## Troubleshooting

If the frontend cannot connect to the backend, make sure the backend is running at:

```text
http://127.0.0.1:8000
```

If Ollama is not detected, confirm that it is installed and running:

```powershell
ollama serve
```

If a PDF produces messy text, it may be scanned, image-heavy, or poorly encoded. This MVP focuses on PDFs with selectable text. OCR support is a good next step.

## Roadmap

- Add OCR for scanned PDFs.
- Add stronger reranking for retrieved chunks.
- Add multi-document workspaces.
- Add streaming answers.
- Add exportable summaries.
- Add evaluation prompts for document QA quality.
