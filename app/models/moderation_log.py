from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class ModerationLog(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    action: str = Field(max_length=50)
    target_type: str = Field(max_length=30)
    target_id: int = Field(index=True)
    reason: str = Field(default="", max_length=500)
    moderator_id: int = Field(foreign_key="user.id", index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)
