from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.chat import AnswerResponse, QuestionRequest
from app.services.chat_service import ChatService

router = APIRouter()


@router.post("/ask", response_model=AnswerResponse)
def ask_question(payload: QuestionRequest, db: Session = Depends(get_db)) -> AnswerResponse:
    service = ChatService(db)
    result = service.answer_question(payload)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found or has no indexed content.",
        )
    return result
