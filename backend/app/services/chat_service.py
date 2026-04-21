from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.chunk import Chunk
from app.models.document import Document
from app.models.question_log import QuestionLog
from app.schemas.chat import AnswerResponse, QuestionRequest, SourceChunk
from app.services.generation import build_answer
from app.services.retrieval import rank_chunks


class ChatService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()

    def answer_question(self, payload: QuestionRequest) -> AnswerResponse | None:
        document = self.db.get(Document, payload.document_id)
        if document is None:
            return None

        query = select(Chunk).where(Chunk.document_id == payload.document_id)
        chunks = list(self.db.scalars(query))
        if not chunks:
            return None

        ranked_chunks = rank_chunks(payload.question, chunks, self.settings.retrieval_limit)
        answer = build_answer(payload.question, ranked_chunks, document.original_name)

        self.db.add(
            QuestionLog(
                document_id=payload.document_id,
                question=payload.question,
                answer=answer,
            )
        )
        self.db.commit()

        return AnswerResponse(
            answer=answer,
            sources=[
                SourceChunk(
                    chunk_id=chunk.id,
                    page_number=chunk.page_number,
                    content=chunk.content,
                )
                for chunk in ranked_chunks
            ],
        )
