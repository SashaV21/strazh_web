"""Add structured AI fields to submission

Revision ID: 002
Revises: 001
Create Date: 2026-06-02
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.orm import Session

from strazh_contracts.analysis_parser import (
    CONFIDENCE_MAP,
    parse_structured_answer,
)

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "submission",
        sa.Column("ai_result", sa.String(length=20), nullable=True),
        schema="strazh",
    )
    op.add_column(
        "submission",
        sa.Column("ai_comment", sa.Text(), nullable=True),
        schema="strazh",
    )
    op.add_column(
        "submission",
        sa.Column("ai_laws", sa.JSON(), nullable=True),
        schema="strazh",
    )

    bind = op.get_bind()
    session = Session(bind=bind)
    submissions = session.execute(
        sa.text(
            "SELECT id, ai_response FROM strazh.submission "
            "WHERE ai_response IS NOT NULL"
        )
    ).fetchall()

    for row in submissions:
        structured = parse_structured_answer(row.ai_response)
        session.execute(
            sa.text(
                "UPDATE strazh.submission SET "
                "ai_result = :ai_result, "
                "ai_comment = :ai_comment, "
                "ai_laws = :ai_laws, "
                "ai_confidence = :ai_confidence, "
                "suspicious = :suspicious "
                "WHERE id = :id"
            ),
            {
                "id": row.id,
                "ai_result": structured.result.value,
                "ai_comment": structured.comment or None,
                "ai_laws": [law.model_dump() for law in structured.laws]
                if structured.laws
                else None,
                "ai_confidence": CONFIDENCE_MAP[structured.result],
                "suspicious": structured.result.value
                in ("consultation", "unknown"),
            },
        )

    session.commit()


def downgrade() -> None:
    op.drop_column("submission", "ai_laws", schema="strazh")
    op.drop_column("submission", "ai_comment", schema="strazh")
    op.drop_column("submission", "ai_result", schema="strazh")
