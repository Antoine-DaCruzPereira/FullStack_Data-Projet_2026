from sqlalchemy import distinct, func, select
from sqlalchemy.orm import Session

from app.models.item import Item
from app.models.reservation import Reservation
from app.models.review import Review
from app.models.tag import Tag, item_tags
from app.models.user_badge import UserBadge


class BadgeRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def completed_as_borrower(self, user_id: int) -> int:
        statement = select(func.count(Reservation.id)).where(
            Reservation.borrower_id == user_id,
            Reservation.statut == "terminee",
        )
        return int(self.db.scalar(statement) or 0)

    def completed_as_lender(self, user_id: int) -> int:
        statement = (
            select(func.count(Reservation.id))
            .join(Reservation.item)
            .where(
                Item.owner_id == user_id,
                Reservation.statut == "terminee",
            )
        )
        return int(self.db.scalar(statement) or 0)

    def metrics_for_user(self, user_id: int) -> dict[str, int | float]:
        lender_count = self.completed_as_lender(user_id)
        borrower_count = self.completed_as_borrower(user_id)
        distinct_borrowers = int(
            self.db.scalar(
                select(func.count(distinct(Reservation.borrower_id)))
                .join(Reservation.item)
                .where(
                    Item.owner_id == user_id,
                    Reservation.statut == "terminee",
                )
            )
            or 0
        )
        distinct_lenders = int(
            self.db.scalar(
                select(func.count(distinct(Item.owner_id)))
                .join(Reservation, Reservation.item_id == Item.id)
                .where(
                    Reservation.borrower_id == user_id,
                    Reservation.statut == "terminee",
                )
            )
            or 0
        )
        review_count, review_average, review_partners, minimum_review = (
            self.db.execute(
                select(
                    func.count(Review.id),
                    func.avg(Review.note),
                    func.count(distinct(Reservation.borrower_id)),
                    func.min(Review.note),
                )
                .join(Review.reservation)
                .join(Reservation.item)
                .where(Item.owner_id == user_id)
            ).one()
        )
        qualified_items = 0
        item_review_counts: list[int] = []
        item_summaries = self.db.execute(
            select(
                Item.id,
                func.count(Review.id),
                func.avg(Review.note),
                func.count(distinct(Reservation.borrower_id)),
            )
            .join(Reservation, Reservation.item_id == Item.id)
            .join(Review, Review.reservation_id == Reservation.id)
            .where(Item.owner_id == user_id)
            .group_by(Item.id)
        )
        for _item_id, count, average, partners in item_summaries:
            item_review_counts.append(int(count))
            if count >= 1000 and average >= 4.8 and partners >= 800:
                qualified_items += 1

        tag_counts: dict[str, int] = {}
        for role, owner_condition in (
            ("lender", Item.owner_id == user_id),
            ("borrower", Reservation.borrower_id == user_id),
        ):
            rows = self.db.execute(
                select(Tag.id, func.count(Reservation.id))
                .join(item_tags, item_tags.c.tag_id == Tag.id)
                .join(Item, Item.id == item_tags.c.item_id)
                .join(Reservation, Reservation.item_id == Item.id)
                .where(
                    owner_condition,
                    Reservation.statut == "terminee",
                )
                .group_by(Tag.id)
            )
            counts = [int(count) for _tag_id, count in rows]
            tag_counts[f"{role}_tags"] = len(counts)
            tag_counts[f"max_{role}_tag_completions"] = max(counts, default=0)

        return {
            "lender": lender_count,
            "borrower": borrower_count,
            "total": lender_count + borrower_count,
            "versatile": int(lender_count > 0 and borrower_count > 0),
            "distinct_borrowers": distinct_borrowers,
            "distinct_lenders": distinct_lenders,
            "reviews": int(review_count or 0),
            "review_average": float(review_average) if review_average is not None else 0.0,
            "review_partners": int(review_partners or 0),
            "minimum_review": int(minimum_review) if minimum_review is not None else 0,
            "best_item_reviews": max(item_review_counts, default=0),
            "qualified_items": qualified_items,
            **tag_counts,
        }

    def list_for_user(self, user_id: int) -> list[UserBadge]:
        statement = (
            select(UserBadge)
            .where(UserBadge.user_id == user_id)
            .order_by(UserBadge.earned_at, UserBadge.id)
        )
        return list(self.db.scalars(statement))

    def has_badge(self, *, user_id: int, badge_code: str) -> bool:
        statement = select(UserBadge.id).where(
            UserBadge.user_id == user_id,
            UserBadge.badge_code == badge_code,
        )
        return self.db.scalar(statement) is not None

    def badge_codes_for_user(self, user_id: int) -> set[str]:
        statement = select(UserBadge.badge_code).where(UserBadge.user_id == user_id)
        return set(self.db.scalars(statement))

    def add(self, *, user_id: int, badge_code: str) -> UserBadge:
        badge = UserBadge(user_id=user_id, badge_code=badge_code)
        self.db.add(badge)
        self.db.flush()
        return badge
