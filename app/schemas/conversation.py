from datetime import datetime

from pydantic import Field

from app.models.conversation import ConversationStatus
from app.schemas.base import APIModel


class ConversationCreate(APIModel):
    title: str = Field(min_length=5, max_length=180)
    content: str = Field(min_length=10, max_length=3000)


class ConversationUpdate(APIModel):
    title: str | None = Field(default=None, min_length=5, max_length=180)
    content: str | None = Field(default=None, min_length=10, max_length=3000)


class ConversationStatusUpdate(APIModel):
    status: ConversationStatus


class ConversationRead(APIModel):
    id: int
    title: str
    content: str
    author_id: int
    status: ConversationStatus
    created_at: datetime
    updated_at: datetime
