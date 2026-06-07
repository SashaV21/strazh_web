"""Initial schema

Revision ID: 001
Revises:
Create Date: 2026-06-02
"""

from alembic import op

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS auth")
    op.execute("CREATE SCHEMA IF NOT EXISTS strazh")


def downgrade() -> None:
    op.execute("DROP SCHEMA IF EXISTS strazh CASCADE")
    op.execute("DROP SCHEMA IF EXISTS auth CASCADE")
