from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentRead(BaseModel):
    id: int
    filename: str
    original_name: str
    pages: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentListResponse(BaseModel):
    items: list[DocumentRead]


class DocumentInsightResponse(BaseModel):
    summary: str
    thought: str
    themes: list[str]
    key_phrases: list[str]
    highlights: list[str]
