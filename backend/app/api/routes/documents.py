from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.document import DocumentInsightResponse, DocumentListResponse, DocumentRead
from app.services.document_service import DocumentService

router = APIRouter()


@router.post("/upload", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> DocumentRead:
    if Path(file.filename or "").suffix.lower() != ".pdf":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only PDF files are supported.")

    service = DocumentService(db)
    document = await service.create_document(file)
    return DocumentRead.model_validate(document)


@router.get("", response_model=DocumentListResponse)
def list_documents(db: Session = Depends(get_db)) -> DocumentListResponse:
    service = DocumentService(db)
    documents = service.list_documents()
    return DocumentListResponse(items=[DocumentRead.model_validate(item) for item in documents])


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(document_id: int, db: Session = Depends(get_db)) -> DocumentRead:
    service = DocumentService(db)
    document = service.get_document(document_id)
    if document is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    return DocumentRead.model_validate(document)


@router.get("/{document_id}/insights", response_model=DocumentInsightResponse)
def get_document_insights(document_id: int, db: Session = Depends(get_db)) -> DocumentInsightResponse:
    service = DocumentService(db)
    insights = service.get_document_insights(document_id)
    if insights is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    return DocumentInsightResponse.model_validate(insights)
