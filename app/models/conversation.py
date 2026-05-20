from datetime import datetime, timezone
from enum import Enum

from sqlmodel import Field, SQLModel


class ConversationStatus(str, Enum):
    open = "open"
    resolved = "resolved"
    locked = "locked"
    hidden = "hidden"


class Conversation(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(max_length=180)
    content: str = Field(max_length=3000)
    author_id: int = Field(foreign_key="user.id", index=True)
    status: ConversationStatus = Field(default=ConversationStatus.open, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
