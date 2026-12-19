from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.item import Item
from app.models.reservation import Reservation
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

    def add(self, *, user_id: int, badge_code: str) -> UserBadge:
        badge = UserBadge(user_id=user_id, badge_code=badge_code)
        self.db.add(badge)
        self.db.flush()
        return badge
