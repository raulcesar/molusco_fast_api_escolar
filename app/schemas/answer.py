from datetime import datetime

from pydantic import Field

from app.schemas.base import APIModel


class AnswerCreate(APIModel):
    content: str = Field(min_length=2, max_length=3000)


class AnswerUpdate(APIModel):
    content: str = Field(min_length=2, max_length=3000)


class AnswerRead(APIModel):
    id: int
    content: str
    author_id: int
    conversation_id: int
    is_solution: bool
    is_hidden: bool
    created_at: datetime
    updated_at: datetime
