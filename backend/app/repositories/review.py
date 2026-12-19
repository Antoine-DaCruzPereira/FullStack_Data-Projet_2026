from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.reservation import Reservation
from app.models.review import Review


class ReviewRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_for_reservation(self, reservation_id: int) -> Review | None:
        statement = select(Review).where(Review.reservation_id == reservation_id)
        return self.db.scalar(statement)

    def list_for_item(self, item_id: int, *, skip: int, limit: int) -> list[Review]:
        statement = (
            select(Review)
            .join(Review.reservation)
            .where(Reservation.item_id == item_id)
            .options(joinedload(Review.reservation).joinedload(Reservation.borrower))
            .order_by(Review.created_at.desc(), Review.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement))

    def add(self, review: Review) -> Review:
        self.db.add(review)
        self.db.flush()
        self.db.refresh(review)
        return review
