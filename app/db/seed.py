from sqlmodel import Session, select

from app.core.security import get_password_hash
from app.db.session import engine
from app.models.user import User, UserRole


def _create_user_if_missing(
    session: Session,
    *,
    full_name: str,
    email: str,
    password: str,
    role: UserRole,
) -> User:
    user = session.exec(select(User).where(User.email == email)).first()
    if user:
        return user

    user = User(
        full_name=full_name,
        email=email,
        password_hash=get_password_hash(password),
        role=role,
        is_active=True,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def seed_initial_data() -> None:
    with Session(engine) as session:
        _create_user_if_missing(
            session,
            full_name="Admin Inicial",
            email="admin@escola.local",
            password="admin1234",
            role=UserRole.admin,
        )
        _create_user_if_missing(
            session,
            full_name="Professor Inicial",
            email="professor@escola.local",
            password="prof1234",
            role=UserRole.teacher,
        )
        _create_user_if_missing(
            session,
            full_name="Aluno Inicial",
            email="aluno@escola.local",
            password="aluno1234",
            role=UserRole.student,
        )


def run() -> None:
    seed_initial_data()
    print("Seed inicial concluido.")


if __name__ == "__main__":
    run()
