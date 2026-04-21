# Planning

## Project Name

PDF RAG Assistant

## Proposal

PDF RAG Assistant is a local application for uploading PDF documents, extracting their text, and asking questions against the document content. It uses retrieval-augmented generation patterns so answers can stay grounded in source snippets instead of relying on unsupported guesses.

## Portfolio Goal

The project is small enough to finish, but broad enough to demonstrate practical Python and AI engineering skills:

- FastAPI backend structure
- file upload handling
- PDF text extraction
- text cleaning and chunking
- local retrieval
- optional local LLM generation with Ollama
- Streamlit product interface
- SQLite persistence
- automated tests

## Target Users

- Technical recruiters reviewing a Python and AI portfolio.
- Developers learning document AI patterns.
- The project owner, for testing and improving local AI workflows.

## MVP Scope

The MVP includes:

- PDF upload
- document metadata storage
- text extraction
- noisy text cleanup
- chunk creation
- local retrieval
- question answering with source snippets
- document summary and reading generation
- local fallback when Ollama is unavailable

## Out of Scope for the MVP

- user authentication
- cloud deployment
- OCR for scanned PDFs
- multi-user workspaces
- advanced vector databases
- payment or usage dashboards

## Success Criteria

The project is portfolio-ready when:

- a user can upload a PDF and ask questions locally
- the assistant can generate an English document reading
- answers include source snippets
- the repository contains clear setup instructions
- local-only privacy expectations are documented
- tests cover the core document and answer pipeline

## Risks

- Some PDFs contain broken text encoding.
- Scanned PDFs require OCR, which is not part of the MVP.
- Retrieval quality depends heavily on chunking and text cleanup.
- Smaller local models may answer less precisely than hosted frontier models.

## Recommended Story

When presenting the project, focus on:

1. the document reading problem
2. the local-first architecture
3. how retrieval grounds answers in source text
4. the fallback behavior without Ollama
5. the next improvements: OCR, reranking, and evaluation
