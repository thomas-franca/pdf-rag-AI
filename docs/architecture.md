# Architecture

## Overview

The project has two main flows:

1. document ingestion
2. document question answering

The backend exposes a FastAPI application, the frontend uses Streamlit, and data is stored locally in SQLite.

## Document Ingestion Flow

1. The user uploads a PDF in the frontend.
2. The frontend sends the file to the FastAPI backend.
3. The ingestion service stores the PDF locally.
4. PyMuPDF extracts selectable text from each page.
5. Text cleanup removes control characters, broken spacing, and noisy fragments.
6. The chunking service splits the clean text into searchable chunks.
7. Document metadata and chunks are saved in SQLite.

## Question Answering Flow

1. The user selects a document and asks a question.
2. The API validates the request.
3. Retrieval searches for the most relevant chunks.
4. The generation service builds an answer from the retrieved context.
5. If Ollama is running, the backend calls the configured local model.
6. If Ollama is unavailable, the backend uses a deterministic local fallback.
7. The API returns the answer and source snippets.

## Document Reading Flow

1. The user clicks the document reading action.
2. The backend gathers representative document chunks.
3. The insights service builds a summary and reading.
4. Ollama improves the result when available.
5. The frontend displays the reading state and final result in English.

## Key Modules

```text
backend/app/
  api/routes/       HTTP endpoints
  core/             settings and shared configuration
  db/               SQLAlchemy session and database setup
  models/           database models
  schemas/          request and response schemas
  services/         ingestion, chunking, retrieval, generation, insights
```

## Design Decisions

### FastAPI

FastAPI keeps the backend explicit, typed, and easy to test. It also provides automatic API documentation through `/docs`.

### Streamlit

Streamlit keeps the frontend fast to build while still giving the project a usable local interface.

### SQLite

SQLite is enough for a local MVP and keeps setup simple for anyone cloning the repository.

### Ollama

Ollama provides optional local LLM generation. This keeps the project private and avoids paid API keys.

### Local Fallback

The fallback answer engine keeps the app usable even when Ollama is not installed. It is intentionally simpler than a real LLM, but useful for demos and tests.

## Implementation Rules

- Keep route handlers thin.
- Keep business logic inside services.
- Keep generated answers grounded in retrieved chunks.
- Return source snippets with document answers.
- Avoid committing local PDFs, databases, logs, or environment secrets.

## Future Improvements

- OCR support for scanned PDFs.
- Better embedding and ranking strategy.
- Multi-document collections.
- Streaming responses.
- Exportable summaries.
- Automated answer quality evaluation.
