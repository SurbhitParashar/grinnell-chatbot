from typing import List

from pydantic import BaseModel, Field


class SourceSnippet(BaseModel):
    url: str
    title: str
    snippet: str
    score: float


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=3)


class ChatResponse(BaseModel):
    answer: str
    confidence: float
    sources: List[SourceSnippet]
    grounded: bool


class IngestRequest(BaseModel):
    seed_urls: List[str]
    max_pages: int = Field(default=50, ge=1, le=200)
    allowed_domains: List[str]
