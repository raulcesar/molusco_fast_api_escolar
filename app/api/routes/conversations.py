from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, or_
from sqlmodel import Session, col, select

from app.api.deps import get_current_active_user, require_roles
from app.core.config import settings
from app.db.session import get_session
from app.models.conversation import Conversation, ConversationStatus
from app.models.moderation_log import ModerationLog
from app.models.user import User, UserRole
from app.schemas.conversation import (
    ConversationCreate,
    ConversationRead,
    ConversationStatusUpdate,
    ConversationUpdate,
)
from app.schemas.moderation import ModeratePayload

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.post("", response_model=ConversationRead, status_code=status.HTTP_201_CREATED)
def create_conversation(
    payload: ConversationCreate,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> Conversation:
    conversation = Conversation(title=payload.title, content=payload.content, author_id=current_user.id)
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation


@router.get("", response_model=list[ConversationRead])
def list_conversations(
    session: Session = Depends(get_session),
    q: str | None = Query(default=None, max_length=120),
    status_filter: ConversationStatus | None = Query(default=None, alias="status"),
    offset: int = 0,
    limit: int = Query(default=20, le=100),
) -> list[Conversation]:
    query = select(Conversation).where(Conversation.status != ConversationStatus.hidden)
    if q:
        query = query.where(
            or_(
                col(Conversation.title).contains(q),
                col(Conversation.content).contains(q),
            )
        )
    if status_filter:
        query = query.where(Conversation.status == status_filter)
    query = query.order_by(desc(col(Conversation.created_at))).offset(offset).limit(limit)
    return list(session.exec(query).all())


@router.get("/{conversation_id}", response_model=ConversationRead)
def get_conversation(conversation_id: int, session: Session = Depends(get_session)) -> Conversation:
    conversation = session.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")
    return conversation


@router.patch("/{conversation_id}", response_model=ConversationRead)
def update_conversation(
    conversation_id: int,
    payload: ConversationUpdate,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> Conversation:
    conversation = session.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")
    allowed = current_user.id == conversation.author_id
    if not allowed:
        raise HTTPException(status_code=403, detail="Sem permissao")

    age_limit = timedelta(minutes=settings.author_edit_window_minutes)
    if datetime.now(timezone.utc) - conversation.created_at > age_limit:
        raise HTTPException(status_code=403, detail="Janela de edicao encerrada")

    if payload.title is not None:
        conversation.title = payload.title
    if payload.content is not None:
        conversation.content = payload.content
    conversation.updated_at = datetime.now(timezone.utc)

    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> None:
    conversation = session.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")
    allowed = current_user.id == conversation.author_id or current_user.role in [UserRole.teacher, UserRole.admin]
    if not allowed:
        raise HTTPException(status_code=403, detail="Sem permissao")
    session.delete(conversation)
    session.commit()


@router.patch("/{conversation_id}/status", response_model=ConversationRead)
def update_conversation_status(
    conversation_id: int,
    payload: ConversationStatusUpdate,
    current_user: User = Depends(require_roles(UserRole.teacher, UserRole.admin)),
    session: Session = Depends(get_session),
) -> Conversation:
    conversation = session.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")
    conversation.status = payload.status
    conversation.updated_at = datetime.now(timezone.utc)
    session.add(conversation)
    session.add(
        ModerationLog(
            action=f"conversation_status_{payload.status.value}",
            target_type="conversation",
            target_id=conversation.id,
            moderator_id=current_user.id,
            reason="",
        )
    )
    session.commit()
    session.refresh(conversation)
    return conversation


@router.post("/{conversation_id}/hide", response_model=ConversationRead)
def hide_conversation(
    conversation_id: int,
    payload: ModeratePayload,
    current_user: User = Depends(require_roles(UserRole.teacher, UserRole.admin)),
    session: Session = Depends(get_session),
) -> Conversation:
    conversation = session.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")
    conversation.status = ConversationStatus.hidden
    conversation.updated_at = datetime.now(timezone.utc)
    session.add(conversation)
    session.add(
        ModerationLog(
            action="conversation_hidden",
            target_type="conversation",
            target_id=conversation.id,
            moderator_id=current_user.id,
            reason=payload.reason,
        )
    )
    session.commit()
    session.refresh(conversation)
    return conversation


@router.post("/{conversation_id}/unhide", response_model=ConversationRead)
def unhide_conversation(
    conversation_id: int,
    payload: ModeratePayload,
    current_user: User = Depends(require_roles(UserRole.teacher, UserRole.admin)),
    session: Session = Depends(get_session),
) -> Conversation:
    conversation = session.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")
    conversation.status = ConversationStatus.open
    conversation.updated_at = datetime.now(timezone.utc)
    session.add(conversation)
    session.add(
        ModerationLog(
            action="conversation_unhidden",
            target_type="conversation",
            target_id=conversation.id,
            moderator_id=current_user.id,
            reason=payload.reason,
        )
    )
    session.commit()
    session.refresh(conversation)
    return conversation
