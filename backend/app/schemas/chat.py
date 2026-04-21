from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    document_id: int
    question: str = Field(min_length=3, max_length=2000)


class SourceChunk(BaseModel):
    chunk_id: int
    page_number: int
    content: str


class AnswerResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
