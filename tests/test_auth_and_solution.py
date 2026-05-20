from app.core.security import get_password_hash
from app.models.answer import Answer
from app.models.conversation import Conversation
from app.models.user import User, UserRole


def test_register_and_login(client):
    payload = {"full_name": "Aluno 1", "email": "aluno1@example.com", "password": "12345678"}
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 201

    login_resp = client.post("/auth/login", json={"email": payload["email"], "password": payload["password"]})
    assert login_resp.status_code == 200
    assert "access_token" in login_resp.json()


def test_author_and_teacher_can_mark_solution(client, session):
    author = User(
        full_name="Aluno Autor",
        email="autor@example.com",
        password_hash=get_password_hash("12345678"),
        role=UserRole.student,
        is_active=True,
    )
    other_student = User(
        full_name="Aluno Outro",
        email="outro@example.com",
        password_hash=get_password_hash("12345678"),
        role=UserRole.student,
        is_active=True,
    )
    teacher = User(
        full_name="Professor",
        email="prof@example.com",
        password_hash=get_password_hash("12345678"),
        role=UserRole.teacher,
        is_active=True,
    )
    session.add(author)
    session.add(other_student)
    session.add(teacher)
    session.commit()
    session.refresh(author)
    session.refresh(other_student)
    session.refresh(teacher)

    conv = Conversation(title="Duvida", content="Conteudo da duvida", author_id=author.id)
    session.add(conv)
    session.commit()
    session.refresh(conv)

    answer = Answer(content="Resposta", author_id=other_student.id, conversation_id=conv.id)
    session.add(answer)
    session.commit()
    session.refresh(answer)

    author_token = client.post(
        "/auth/login",
        json={"email": "autor@example.com", "password": "12345678"},
    ).json()["access_token"]
    teacher_token = client.post(
        "/auth/login",
        json={"email": "prof@example.com", "password": "12345678"},
    ).json()["access_token"]

    by_author = client.post(
        f"/answers/{answer.id}/mark-solution",
        headers={"Authorization": f"Bearer {author_token}"},
    )
    assert by_author.status_code == 200
    assert by_author.json()["is_solution"] is True

    by_teacher = client.post(
        f"/answers/{answer.id}/unmark-solution",
        headers={"Authorization": f"Bearer {teacher_token}"},
    )
    assert by_teacher.status_code == 200
    assert by_teacher.json()["is_solution"] is False
