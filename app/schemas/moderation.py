from datetime import datetime

from pydantic import Field

from app.schemas.base import APIModel


class ModeratePayload(APIModel):
    reason: str = Field(default="", max_length=500)


class ModerationLogRead(APIModel):
    id: int
    action: str
    target_type: str
    target_id: int
    reason: str
    moderator_id: int
    created_at: datetime
