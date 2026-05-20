# Molusco Backend

Backend em FastAPI + SQLModel para um forum escolar onde alunos e professores interagem em conversas e respostas.

## Stack

- FastAPI
- SQLModel
- PostgreSQL
- Alembic
- JWT (python-jose)

## Requisitos

- Python 3.11+
- PostgreSQL 16+

## Configuracao

1. Copie o arquivo de ambiente:

```bash
cp .env.example .env
```

2. Ajuste os valores no `.env`.

3. Instale dependencias:

```bash
pip install -e .[dev]
```

## Rodar local

```bash
uvicorn app.main:app --reload
```

Healthcheck: `GET /health`

## Migracoes

Aplicar:

```bash
alembic upgrade head
```

Criar nova migracao:

```bash
alembic revision --autogenerate -m "mensagem"
```

## Seed inicial

Depois de aplicar as migracoes, rode:

```bash
python -m app.db.seed
```

Usuarios criados (se nao existirem):

- admin: `admin@escola.local` / `admin1234`
- professor: `professor@escola.local` / `prof1234`
- aluno: `aluno@escola.local` / `aluno1234`

## Docker

```bash
cp .env.example .env
docker compose up --build
```

## Frontend (Vue 3)

O frontend foi criado em `frontend/` com Vue 3 + Vite + TypeScript + Pinia + Tailwind.

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Build de producao:

```bash
npm run build
```

## Testes

```bash
pytest
```

## Regras de permissao (MVP)

- Aluno: cria conversas, responde, edita seu conteudo dentro da janela configurada.
- Professor/Admin: moderam conteudo, alteram status de conversa e veem logs.
- Marcacao de solucao: permitido para autor da conversa e para professor/admin.

## Rotas principais

- Auth: `POST /auth/register`, `POST /auth/login`, `GET /auth/me`
- Users: `GET /users/me`, `GET /users` (admin), `PATCH /users/{id}/role` (admin), `PATCH /users/{id}/active` (admin)
- Conversations: CRUD basico + `PATCH /conversations/{id}/status`, `POST /conversations/{id}/hide`, `POST /conversations/{id}/unhide`
- Answers: CRUD basico + `POST /answers/{id}/mark-solution`, `POST /answers/{id}/unmark-solution`, `POST /answers/{id}/hide`, `POST /answers/{id}/unhide`
- Moderation: `GET /moderation/logs`
