"""Add date-specific waitlist entries.

Revision ID: 20261219_0002
Revises: 20261219_0001
"""

from alembic import op
import sqlalchemy as sa

revision = "20261219_0002"
down_revision = "20261219_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "waitlist_entries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("item_id", sa.Integer(), nullable=False),
        sa.Column("date_debut", sa.Date(), nullable=False),
        sa.Column("date_fin", sa.Date(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "date_fin > date_debut",
            name="ck_waitlist_entries_dates_coherentes",
        ),
        sa.ForeignKeyConstraint(
            ["item_id"],
            ["items.id"],
            name="fk_waitlist_entries_item_id_items",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fk_waitlist_entries_user_id_users",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_waitlist_entries"),
        sa.UniqueConstraint(
            "user_id",
            "item_id",
            "date_debut",
            "date_fin",
            name="uq_waitlist_entries_user_item_dates",
        ),
    )
    op.create_index(
        "ix_waitlist_entries_user_id",
        "waitlist_entries",
        ["user_id"],
        unique=False,
    )
    op.create_index(
        "ix_waitlist_entries_item_id",
        "waitlist_entries",
        ["item_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_waitlist_entries_item_id", table_name="waitlist_entries")
    op.drop_index("ix_waitlist_entries_user_id", table_name="waitlist_entries")
    op.drop_table("waitlist_entries")
