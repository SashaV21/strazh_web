"""Email verification code + custom laws

Revision ID: 005
Revises: 004
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "005"
down_revision = "004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "auth_email_verification",
        sa.Column("code", sa.String(8), nullable=True),
        schema="auth",
    )
    op.create_table(
        "strazh_custom_law",
        sa.Column("id", postgresql.UUID(), nullable=False),
        sa.Column("title", sa.String(512), nullable=False),
        sa.Column("url", sa.String(512), nullable=False),
        sa.Column("category", sa.String(64), nullable=False),
        sa.Column("external_id", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("external_id"),
        schema="strazh",
    )


def downgrade() -> None:
    op.drop_table("strazh_custom_law", schema="strazh")
    op.drop_column("auth_email_verification", "code", schema="auth")
