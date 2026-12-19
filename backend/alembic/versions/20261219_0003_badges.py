"""Add user contribution badges and backfill existing completions.

Revision ID: 20261219_0003
Revises: 20261219_0002
"""

from alembic import op
import sqlalchemy as sa

revision = "20261219_0003"
down_revision = "20261219_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user_badges",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("badge_code", sa.String(length=64), nullable=False),
        sa.Column(
            "earned_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fk_user_badges_user_id_users",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_user_badges"),
        sa.UniqueConstraint(
            "user_id",
            "badge_code",
            name="uq_user_badges_user_code",
        ),
    )
    op.create_index("ix_user_badges_user_id", "user_badges", ["user_id"], unique=False)

    op.execute(
        """
        INSERT INTO user_badges (user_id, badge_code)
        SELECT u.id, 'first_contribution'
        FROM users AS u
        WHERE EXISTS (
            SELECT 1
            FROM reservations AS r
            LEFT JOIN items AS i ON i.id = r.item_id
            WHERE r.statut = 'terminee'
              AND (r.borrower_id = u.id OR i.owner_id = u.id)
        )
        """
    )
    op.execute(
        """
        INSERT INTO user_badges (user_id, badge_code)
        SELECT i.owner_id, 'regular_lender'
        FROM reservations AS r
        JOIN items AS i ON i.id = r.item_id
        WHERE r.statut = 'terminee'
        GROUP BY i.owner_id
        HAVING COUNT(*) >= 3
        """
    )
    op.execute(
        """
        INSERT INTO user_badges (user_id, badge_code)
        SELECT r.borrower_id, 'regular_borrower'
        FROM reservations AS r
        WHERE r.statut = 'terminee'
        GROUP BY r.borrower_id
        HAVING COUNT(*) >= 3
        """
    )
    op.execute(
        """
        INSERT INTO user_badges (user_id, badge_code)
        SELECT u.id, 'versatile_member'
        FROM users AS u
        WHERE EXISTS (
            SELECT 1
            FROM reservations AS r
            WHERE r.borrower_id = u.id AND r.statut = 'terminee'
        )
          AND EXISTS (
            SELECT 1
            FROM reservations AS r
            JOIN items AS i ON i.id = r.item_id
            WHERE i.owner_id = u.id AND r.statut = 'terminee'
        )
        """
    )


def downgrade() -> None:
    op.drop_index("ix_user_badges_user_id", table_name="user_badges")
    op.drop_table("user_badges")
