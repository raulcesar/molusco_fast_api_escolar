"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-05-20
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("full_name", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index(op.f("ix_user_email"), "user", ["email"], unique=False)

    op.create_table(
        "conversation",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("content", sa.String(length=3000), nullable=False),
        sa.Column("author_id", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["author_id"], ["user.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_conversation_author_id"), "conversation", ["author_id"], unique=False)
    op.create_index(op.f("ix_conversation_status"), "conversation", ["status"], unique=False)
    op.create_index(op.f("ix_conversation_created_at"), "conversation", ["created_at"], unique=False)

    op.create_table(
        "answer",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("content", sa.String(length=3000), nullable=False),
        sa.Column("author_id", sa.Integer(), nullable=False),
        sa.Column("conversation_id", sa.Integer(), nullable=False),
        sa.Column("is_solution", sa.Boolean(), nullable=False),
        sa.Column("is_hidden", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["author_id"], ["user.id"]),
        sa.ForeignKeyConstraint(["conversation_id"], ["conversation.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_answer_author_id"), "answer", ["author_id"], unique=False)
    op.create_index(op.f("ix_answer_conversation_id"), "answer", ["conversation_id"], unique=False)
    op.create_index(op.f("ix_answer_is_hidden"), "answer", ["is_hidden"], unique=False)
    op.create_index(op.f("ix_answer_is_solution"), "answer", ["is_solution"], unique=False)
    op.create_index(op.f("ix_answer_created_at"), "answer", ["created_at"], unique=False)

    op.create_table(
        "moderationlog",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("action", sa.String(length=50), nullable=False),
        sa.Column("target_type", sa.String(length=30), nullable=False),
        sa.Column("target_id", sa.Integer(), nullable=False),
        sa.Column("reason", sa.String(length=500), nullable=False),
        sa.Column("moderator_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["moderator_id"], ["user.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_moderationlog_target_id"), "moderationlog", ["target_id"], unique=False)
    op.create_index(op.f("ix_moderationlog_moderator_id"), "moderationlog", ["moderator_id"], unique=False)
    op.create_index(op.f("ix_moderationlog_created_at"), "moderationlog", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_moderationlog_created_at"), table_name="moderationlog")
    op.drop_index(op.f("ix_moderationlog_moderator_id"), table_name="moderationlog")
    op.drop_index(op.f("ix_moderationlog_target_id"), table_name="moderationlog")
    op.drop_table("moderationlog")

    op.drop_index(op.f("ix_answer_created_at"), table_name="answer")
    op.drop_index(op.f("ix_answer_is_solution"), table_name="answer")
    op.drop_index(op.f("ix_answer_is_hidden"), table_name="answer")
    op.drop_index(op.f("ix_answer_conversation_id"), table_name="answer")
    op.drop_index(op.f("ix_answer_author_id"), table_name="answer")
    op.drop_table("answer")

    op.drop_index(op.f("ix_conversation_created_at"), table_name="conversation")
    op.drop_index(op.f("ix_conversation_status"), table_name="conversation")
    op.drop_index(op.f("ix_conversation_author_id"), table_name="conversation")
    op.drop_table("conversation")

    op.drop_index(op.f("ix_user_email"), table_name="user")
    op.drop_table("user")
