# Roadmap

## Version 1: Local MVP

- FastAPI backend
- Streamlit frontend
- PDF upload
- PyMuPDF text extraction
- text cleaning
- chunking
- SQLite persistence
- local retrieval
- document question answering
- document reading and summary
- optional Ollama integration
- tests for the core pipeline

## Version 1.1: Retrieval Quality

- tune chunk sizes
- improve query scoring
- add source highlighting
- add stronger handling for noisy PDF text
- improve fallback answers when Ollama is unavailable

## Version 1.2: Local AI Experience

- expose Ollama status more clearly
- allow model selection from the UI
- support larger local context windows when the model allows it
- add loading states for long document readings

## Version 2: Document Intelligence

- OCR for scanned PDFs
- table-aware extraction
- multi-document collections
- document comparison
- exportable notes and summaries
- conversation history per document

## Version 3: Portfolio Polish

- screenshots
- short demo video
- architecture diagram
- example public PDF for testing
- GitHub Actions test workflow
- packaged release instructions

## Minimum GitHub Release Checklist

- no uploaded PDFs committed
- no local database committed
- no `.env` committed
- README written in English
- setup works from a fresh clone
- tests pass locally
- Ollama setup documented
