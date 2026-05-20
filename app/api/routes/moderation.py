from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select

from app.api.deps import require_roles
from app.db.session import get_session
from app.models.moderation_log import ModerationLog
from app.models.user import User, UserRole
from app.schemas.moderation import ModerationLogRead

router = APIRouter(prefix="/moderation", tags=["moderation"])


@router.get("/logs", response_model=list[ModerationLogRead])
def list_logs(
    _: User = Depends(require_roles(UserRole.teacher, UserRole.admin)),
    session: Session = Depends(get_session),
    offset: int = 0,
    limit: int = Query(default=100, le=300),
) -> list[ModerationLog]:
    query = select(ModerationLog).order_by(ModerationLog.created_at.desc()).offset(offset).limit(limit)
    return list(session.exec(query).all())
