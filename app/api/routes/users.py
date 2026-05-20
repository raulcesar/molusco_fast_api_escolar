from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.api.deps import get_current_active_user, require_roles
from app.db.session import get_session
from app.models.user import User, UserRole
from app.schemas.user import UserActiveUpdate, UserRead, UserRoleUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
def get_me(current_user: User = Depends(get_current_active_user)) -> User:
    return current_user


@router.get("", response_model=list[UserRead])
def list_users(
    _: User = Depends(require_roles(UserRole.admin)),
    session: Session = Depends(get_session),
) -> list[User]:
    return list(session.exec(select(User).order_by(User.created_at.desc())).all())


@router.patch("/{user_id}/role", response_model=UserRead)
def update_user_role(
    user_id: int,
    payload: UserRoleUpdate,
    _: User = Depends(require_roles(UserRole.admin)),
    session: Session = Depends(get_session),
) -> User:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario nao encontrado")
    user.role = payload.role
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.patch("/{user_id}/active", response_model=UserRead)
def update_user_active(
    user_id: int,
    payload: UserActiveUpdate,
    _: User = Depends(require_roles(UserRole.admin)),
    session: Session = Depends(get_session),
) -> User:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario nao encontrado")
    user.is_active = payload.is_active
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
