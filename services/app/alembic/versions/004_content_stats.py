"""Blog, practice, reports, search history

Revision ID: 004
Revises: 003
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "004"
down_revision = "003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "strazh_blog_post",
        sa.Column("id", postgresql.UUID(), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("slug", sa.String(255), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("published", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("author_id", postgresql.UUID(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["author_id"], ["auth.auth_user.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
        schema="strazh",
    )
    op.create_table(
        "strazh_search_history",
        sa.Column("id", postgresql.UUID(), nullable=False),
        sa.Column("user_id", postgresql.UUID(), nullable=False),
        sa.Column("context", sa.String(32), nullable=False),
        sa.Column("query", sa.String(512), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["auth.auth_user.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        schema="strazh",
    )
    op.create_index(
        "ix_strazh_search_history_user_id",
        "strazh_search_history",
        ["user_id"],
        schema="strazh",
    )
    op.create_table(
        "strazh_practice_item",
        sa.Column("id", postgresql.UUID(), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("category", sa.String(64), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("url", sa.String(512), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        schema="strazh",
    )
    op.create_table(
        "strazh_generated_report",
        sa.Column("id", postgresql.UUID(), nullable=False),
        sa.Column("user_id", postgresql.UUID(), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("data", postgresql.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["auth.auth_user.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        schema="strazh",
    )


def downgrade() -> None:
    op.drop_table("strazh_generated_report", schema="strazh")
    op.drop_table("strazh_practice_item", schema="strazh")
    op.drop_index("ix_strazh_search_history_user_id", schema="strazh")
    op.drop_table("strazh_search_history", schema="strazh")
    op.drop_table("strazh_blog_post", schema="strazh")
