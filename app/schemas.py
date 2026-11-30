"""Shape of the data the server accepts."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    session_id: str = Field(pattern=r"^[0-9a-fA-F-]{36}$")


class Evaluation(BaseModel):
    question: str
    answer: str
    scores: dict | None = None
    error: str | None = None


class Report(BaseModel):
    results: list[Evaluation] = Field(min_length=1, max_length=50)
