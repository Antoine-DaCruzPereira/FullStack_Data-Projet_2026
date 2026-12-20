"""Backfill advanced, measurable badge tiers.

Revision ID: 20261220_0004
Revises: 20261219_0003
"""
from alembic import op

revision = "20261220_0004"
down_revision = "20261219_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        WITH lender_counts AS (
            SELECT i.owner_id AS user_id,
                   COUNT(r.id) AS completed_count,
                   COUNT(DISTINCT r.borrower_id) AS distinct_borrowers
            FROM reservations AS r
            JOIN items AS i ON i.id = r.item_id
            WHERE r.statut = 'terminee'
            GROUP BY i.owner_id
        ),
        borrower_counts AS (
            SELECT r.borrower_id AS user_id,
                   COUNT(r.id) AS completed_count,
                   COUNT(DISTINCT i.owner_id) AS distinct_lenders
            FROM reservations AS r
            JOIN items AS i ON i.id = r.item_id
            WHERE r.statut = 'terminee'
            GROUP BY r.borrower_id
        ),
        review_counts AS (
            SELECT i.owner_id AS user_id,
                   COUNT(rv.id) AS review_count,
                   AVG(rv.note) AS average_rating,
                   COUNT(DISTINCT r.borrower_id) AS distinct_reviewers,
                   MIN(rv.note) AS minimum_rating
            FROM reviews AS rv
            JOIN reservations AS r ON r.id = rv.reservation_id
            JOIN items AS i ON i.id = r.item_id
            GROUP BY i.owner_id
        ),
        item_review_counts AS (
            SELECT i.owner_id AS user_id,
                   i.id AS item_id,
                   COUNT(rv.id) AS review_count,
                   AVG(rv.note) AS average_rating,
                   COUNT(DISTINCT r.borrower_id) AS distinct_reviewers
            FROM items AS i
            JOIN reservations AS r ON r.item_id = i.id
            JOIN reviews AS rv ON rv.reservation_id = r.id
            GROUP BY i.owner_id, i.id
        ),
        tag_exploration AS (
            SELECT r.borrower_id AS user_id,
                   COUNT(DISTINCT it.tag_id) AS distinct_tags
            FROM reservations AS r
            JOIN item_tags AS it ON it.item_id = r.item_id
            WHERE r.statut = 'terminee'
            GROUP BY r.borrower_id
        ),
        tag_specialists AS (
            SELECT r.borrower_id AS user_id,
                   it.tag_id,
                   COUNT(r.id) AS completed_count
            FROM reservations AS r
            JOIN item_tags AS it ON it.item_id = r.item_id
            WHERE r.statut = 'terminee'
            GROUP BY r.borrower_id, it.tag_id
        ),
        total_counts AS (
            SELECT user_id, SUM(completed_count) AS completed_count
            FROM (
                SELECT user_id, completed_count FROM lender_counts
                UNION ALL
                SELECT user_id, completed_count FROM borrower_counts
            ) AS role_counts
            GROUP BY user_id
        ),
        qualified_items AS (
            SELECT user_id, COUNT(item_id) AS item_count
            FROM item_review_counts
            WHERE review_count >= 1000
              AND average_rating >= 4.8
              AND distinct_reviewers >= 800
            GROUP BY user_id
        ),
        new_awards AS (
            SELECT user_id, 'experienced_lender' AS badge_code
            FROM lender_counts
            WHERE completed_count >= 100
            UNION ALL
            SELECT user_id, 'confirmed_lender'
            FROM lender_counts
            WHERE completed_count >= 250 AND distinct_borrowers >= 150
            UNION ALL
            SELECT user_id, 'community_pillar'
            FROM lender_counts
            WHERE completed_count >= 750
            UNION ALL
            SELECT user_id, 'experienced_borrower'
            FROM borrower_counts
            WHERE completed_count >= 100 AND distinct_lenders >= 50
            UNION ALL
            SELECT user_id, 'confirmed_borrower'
            FROM borrower_counts
            WHERE completed_count >= 250 AND distinct_lenders >= 100
            UNION ALL
            SELECT user_id, 'trusted_network'
            FROM lender_counts
            WHERE distinct_borrowers >= 200
            UNION ALL
            SELECT user_id, 'tag_explorer'
            FROM tag_exploration
            WHERE distinct_tags >= 50
            UNION ALL
            SELECT DISTINCT user_id, 'tag_specialist'
            FROM tag_specialists
            WHERE completed_count >= 200
            UNION ALL
            SELECT user_id, 'appreciated_lender'
            FROM review_counts
            WHERE review_count >= 100
              AND average_rating >= 4.7
              AND distinct_reviewers >= 80
            UNION ALL
            SELECT user_id, 'confirmed_reputation'
            FROM review_counts
            WHERE review_count >= 250
              AND average_rating >= 4.8
              AND distinct_reviewers >= 150
            UNION ALL
            SELECT user_id, 'lasting_trust'
            FROM review_counts
            WHERE review_count >= 500
              AND average_rating >= 4.7
              AND distinct_reviewers >= 250
            UNION ALL
            SELECT user_id, 'no_bad_surprises'
            FROM review_counts
            WHERE review_count >= 2000
              AND average_rating >= 4.8
              AND minimum_rating >= 3
            UNION ALL
            SELECT DISTINCT user_id, 'popular_item'
            FROM item_review_counts
            WHERE review_count >= 1000
              AND average_rating >= 4.8
              AND distinct_reviewers >= 800
            UNION ALL
            SELECT user_id, 'recognized_catalog'
            FROM qualified_items
            WHERE item_count >= 3
            UNION ALL
            SELECT user_id, 'engaged_member'
            FROM total_counts
            WHERE completed_count >= 1000
        )
        INSERT INTO user_badges (user_id, badge_code)
        SELECT user_id, badge_code FROM new_awards
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DELETE FROM user_badges
        WHERE badge_code IN (
            'experienced_lender',
            'confirmed_lender',
            'community_pillar',
            'experienced_borrower',
            'confirmed_borrower',
            'trusted_network',
            'tag_explorer',
            'tag_specialist',
            'appreciated_lender',
            'confirmed_reputation',
            'lasting_trust',
            'no_bad_surprises',
            'popular_item',
            'recognized_catalog',
            'engaged_member'
        )
        """
    )
