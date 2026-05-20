from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import asc, desc
from sqlmodel import Session, col, select

from app.api.deps import get_current_active_user, require_roles
from app.core.config import settings
from app.db.session import get_session
from app.models.answer import Answer
from app.models.conversation import Conversation, ConversationStatus
from app.models.moderation_log import ModerationLog
from app.models.user import User, UserRole
from app.schemas.answer import AnswerCreate, AnswerRead, AnswerUpdate
from app.schemas.moderation import ModeratePayload

router = APIRouter(prefix="/answers", tags=["answers"])


@router.post("/conversation/{conversation_id}", response_model=AnswerRead, status_code=status.HTTP_201_CREATED)
def create_answer(
    conversation_id: int,
    payload: AnswerCreate,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> Answer:
    conversation = session.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")
    if conversation.status in [ConversationStatus.locked, ConversationStatus.hidden]:
        raise HTTPException(status_code=403, detail="Conversa nao permite respostas")

    answer = Answer(content=payload.content, author_id=current_user.id, conversation_id=conversation_id)
    session.add(answer)
    session.commit()
    session.refresh(answer)
    return answer


@router.get("/conversation/{conversation_id}", response_model=list[AnswerRead])
def list_answers(
    conversation_id: int,
    session: Session = Depends(get_session),
    offset: int = 0,
    limit: int = Query(default=50, le=200),
) -> list[Answer]:
    query = (
        select(Answer)
        .where(Answer.conversation_id == conversation_id, Answer.is_hidden == False)  # noqa: E712
        .order_by(desc(col(Answer.is_solution)), asc(col(Answer.created_at)))
        .offset(offset)
        .limit(limit)
    )
    return list(session.exec(query).all())


@router.patch("/{answer_id}", response_model=AnswerRead)
def update_answer(
    answer_id: int,
    payload: AnswerUpdate,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> Answer:
    answer = session.get(Answer, answer_id)
    if not answer:
        raise HTTPException(status_code=404, detail="Resposta nao encontrada")
    if current_user.id != answer.author_id:
        raise HTTPException(status_code=403, detail="Sem permissao")

    age_limit = timedelta(minutes=settings.author_edit_window_minutes)
    if datetime.now(timezone.utc) - answer.created_at > age_limit:
        raise HTTPException(status_code=403, detail="Janela de edicao encerrada")

    answer.content = payload.content
    answer.updated_at = datetime.now(timezone.utc)
    session.add(answer)
    session.commit()
    session.refresh(answer)
    return answer


@router.delete("/{answer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_answer(
    answer_id: int,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> None:
    answer = session.get(Answer, answer_id)
    if not answer:
        raise HTTPException(status_code=404, detail="Resposta nao encontrada")
    allowed = current_user.id == answer.author_id or current_user.role in [UserRole.teacher, UserRole.admin]
    if not allowed:
        raise HTTPException(status_code=403, detail="Sem permissao")
    session.delete(answer)
    session.commit()


@router.post("/{answer_id}/mark-solution", response_model=AnswerRead)
def mark_solution(
    answer_id: int,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> Answer:
    answer = session.get(Answer, answer_id)
    if not answer:
        raise HTTPException(status_code=404, detail="Resposta nao encontrada")
    conversation = session.get(Conversation, answer.conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")

    allowed = current_user.role in [UserRole.teacher, UserRole.admin] or current_user.id == conversation.author_id
    if not allowed:
        raise HTTPException(status_code=403, detail="Sem permissao para marcar solucao")

    existing_solution = session.exec(
        select(Answer).where(Answer.conversation_id == conversation.id, Answer.is_solution == True)  # noqa: E712
    ).first()
    if existing_solution and existing_solution.id != answer.id:
        existing_solution.is_solution = False
        session.add(existing_solution)

    answer.is_solution = True
    session.add(answer)
    session.commit()
    session.refresh(answer)
    return answer


@router.post("/{answer_id}/unmark-solution", response_model=AnswerRead)
def unmark_solution(
    answer_id: int,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> Answer:
    answer = session.get(Answer, answer_id)
    if not answer:
        raise HTTPException(status_code=404, detail="Resposta nao encontrada")
    conversation = session.get(Conversation, answer.conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa nao encontrada")

    allowed = current_user.role in [UserRole.teacher, UserRole.admin] or current_user.id == conversation.author_id
    if not allowed:
        raise HTTPException(status_code=403, detail="Sem permissao para desmarcar solucao")

    answer.is_solution = False
    session.add(answer)
    session.commit()
    session.refresh(answer)
    return answer


@router.post("/{answer_id}/hide", response_model=AnswerRead)
def hide_answer(
    answer_id: int,
    payload: ModeratePayload,
    current_user: User = Depends(require_roles(UserRole.teacher, UserRole.admin)),
    session: Session = Depends(get_session),
) -> Answer:
    answer = session.get(Answer, answer_id)
    if not answer:
        raise HTTPException(status_code=404, detail="Resposta nao encontrada")
    answer.is_hidden = True
    session.add(answer)
    session.add(
        ModerationLog(
            action="answer_hidden",
            target_type="answer",
            target_id=answer.id,
            moderator_id=current_user.id,
            reason=payload.reason,
        )
    )
    session.commit()
    session.refresh(answer)
    return answer


@router.post("/{answer_id}/unhide", response_model=AnswerRead)
def unhide_answer(
    answer_id: int,
    payload: ModeratePayload,
    current_user: User = Depends(require_roles(UserRole.teacher, UserRole.admin)),
    session: Session = Depends(get_session),
) -> Answer:
    answer = session.get(Answer, answer_id)
    if not answer:
        raise HTTPException(status_code=404, detail="Resposta nao encontrada")
    answer.is_hidden = False
    session.add(answer)
    session.add(
        ModerationLog(
            action="answer_unhidden",
            target_type="answer",
            target_id=answer.id,
            moderator_id=current_user.id,
            reason=payload.reason,
        )
    )
    session.commit()
    session.refresh(answer)
    return answer
