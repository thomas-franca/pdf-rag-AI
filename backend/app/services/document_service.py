from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.chunk import Chunk
from app.models.document import Document
from app.services.chunking import chunk_text
from app.services.embeddings import embed_texts, serialize_embedding
from app.services.ingestion import extract_pdf_pages, extract_pdf_text
from app.services.insights import build_document_insights


class DocumentService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()

    async def create_document(self, file: UploadFile) -> Document:
        file_bytes = await file.read()
        text, pages = extract_pdf_text(file_bytes)

        stored_name = f"{uuid4()}.pdf"
        target_path = self.settings.uploads_dir / stored_name
        target_path.write_bytes(file_bytes)

        document = Document(
            filename=stored_name,
            original_name=file.filename or stored_name,
            pages=pages,
            status="indexed" if text else "empty",
        )
        self.db.add(document)
        self.db.flush()

        indexed_chunks: list[tuple[int, str]] = []
        for page_number, page_text in extract_pdf_pages(file_bytes):
            for chunk in chunk_text(page_text):
                indexed_chunks.append((page_number, chunk))

        if not indexed_chunks and text:
            for chunk in chunk_text(text):
                indexed_chunks.append((1, chunk))

        chunk_embeddings = embed_texts([content for _, content in indexed_chunks])

        for index, ((page_number, chunk), embedding) in enumerate(zip(indexed_chunks, chunk_embeddings, strict=False)):
            chunk_row = Chunk(
                document_id=document.id,
                page_number=page_number,
                chunk_index=index,
                content=chunk,
                embedding=serialize_embedding(embedding),
            )
            self.db.add(chunk_row)

        self.db.commit()
        self.db.refresh(document)
        return document

    def list_documents(self) -> list[Document]:
        query = select(Document).order_by(Document.created_at.desc())
        return list(self.db.scalars(query))

    def get_document(self, document_id: int) -> Document | None:
        return self.db.get(Document, document_id)

    def get_document_insights(self, document_id: int) -> dict[str, object] | None:
        document = self.db.get(Document, document_id)
        if document is None:
            return None

        query = select(Chunk).where(Chunk.document_id == document_id).order_by(Chunk.page_number, Chunk.chunk_index)
        chunks = list(self.db.scalars(query))
        return build_document_insights(document.original_name, chunks)
