"""BPMN domain: subscriptions, activity log, fragment fields, email verification

Revision ID: 003
Revises: 002
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "auth_user",
        sa.Column("email_verified_at", sa.DateTime(timezone=True), nullable=True),
        schema="auth",
    )
    op.create_table(
        "auth_email_verification",
        sa.Column("id", postgresql.UUID(), nullable=False),
        sa.Column("user_id", postgresql.UUID(), nullable=False),
        sa.Column("token", sa.String(64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["auth.auth_user.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token"),
        schema="auth",
    )
    op.create_index(
        "ix_auth_email_verification_user_id",
        "auth_email_verification",
        ["user_id"],
        schema="auth",
    )

    op.create_table(
        "strazh_user_subscription",
        sa.Column("id", postgresql.UUID(), nullable=False),
        sa.Column("user_id", postgresql.UUID(), nullable=False),
        sa.Column("plan", sa.String(20), nullable=False, server_default="trial"),
        sa.Column("trial_checks_used", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("trial_checks_limit", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["auth.auth_user.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
        schema="strazh",
    )

    op.create_table(
        "strazh_activity_log",
        sa.Column("id", postgresql.UUID(), nullable=False),
        sa.Column("user_id", postgresql.UUID(), nullable=False),
        sa.Column("action", sa.String(64), nullable=False),
        sa.Column("submission_id", postgresql.UUID(), nullable=True),
        sa.Column("metadata", postgresql.JSON(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["auth.auth_user.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["submission_id"],
            ["strazh.strazh_submission.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
        schema="strazh",
    )
    op.create_index(
        "ix_strazh_activity_log_user_id",
        "strazh_activity_log",
        ["user_id"],
        schema="strazh",
    )

    op.add_column(
        "strazh_submission",
        sa.Column("fragment_class", sa.String(32), nullable=True),
        schema="strazh",
    )
    op.add_column(
        "strazh_submission",
        sa.Column("task_name", sa.String(255), nullable=True),
        schema="strazh",
    )
    op.add_column(
        "strazh_submission",
        sa.Column("fragment_description", sa.Text(), nullable=True),
        schema="strazh",
    )
    op.add_column(
        "strazh_submission",
        sa.Column("grammar_ok", sa.Boolean(), nullable=True),
        schema="strazh",
    )
    op.add_column(
        "strazh_submission",
        sa.Column("grammar_issues", postgresql.JSON(), nullable=True),
        schema="strazh",
    )
    op.add_column(
        "strazh_submission",
        sa.Column("template_data", postgresql.JSON(), nullable=True),
        schema="strazh",
    )

    op.execute(
        """
        UPDATE strazh.strazh_submission SET fragment_class = CASE
            WHEN ai_result = 'illegal' THEN 'bad'
            WHEN ai_result IN ('consultation', 'unknown') THEN 'needs_explanation'
            WHEN ai_result = 'legal' THEN 'unfinished'
            ELSE 'needs_explanation'
        END
        WHERE fragment_class IS NULL AND ai_result IS NOT NULL
        """
    )


def downgrade() -> None:
    op.drop_column("strazh_submission", "template_data", schema="strazh")
    op.drop_column("strazh_submission", "grammar_issues", schema="strazh")
    op.drop_column("strazh_submission", "grammar_ok", schema="strazh")
    op.drop_column("strazh_submission", "fragment_description", schema="strazh")
    op.drop_column("strazh_submission", "task_name", schema="strazh")
    op.drop_column("strazh_submission", "fragment_class", schema="strazh")
    op.drop_table("strazh_activity_log", schema="strazh")
    op.drop_table("strazh_user_subscription", schema="strazh")
    op.drop_index("ix_auth_email_verification_user_id", schema="auth")
    op.drop_table("auth_email_verification", schema="auth")
    op.drop_column("auth_user", "email_verified_at", schema="auth")
