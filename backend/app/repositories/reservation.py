from datetime import date

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.item import Item
from app.models.reservation import Reservation


class ReservationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, reservation_id: int) -> Reservation | None:
        statement = (
            select(Reservation)
            .options(
                joinedload(Reservation.item).joinedload(Item.owner),
                joinedload(Reservation.borrower),
                joinedload(Reservation.review),
            )
            .where(Reservation.id == reservation_id)
        )
        return self.db.scalar(statement)

    def list_for_user(
        self,
        *,
        user_id: int,
        item_id: int | None,
        skip: int,
        limit: int,
    ) -> list[Reservation]:
        statement = (
            select(Reservation)
            .join(Reservation.item)
            .options(
                joinedload(Reservation.item).joinedload(Item.owner),
                joinedload(Reservation.borrower),
                joinedload(Reservation.review),
            )
            .where(or_(Reservation.borrower_id == user_id, Item.owner_id == user_id))
        )
        if item_id is not None:
            statement = statement.where(Reservation.item_id == item_id)
        statement = statement.order_by(Reservation.date_debut.desc(), Reservation.id.desc())
        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).unique())

    def list_for_borrower(
        self,
        *,
        borrower_id: int,
        skip: int,
        limit: int,
    ) -> list[Reservation]:
        statement = (
            select(Reservation)
            .options(
                joinedload(Reservation.item).joinedload(Item.owner),
                joinedload(Reservation.borrower),
                joinedload(Reservation.review),
            )
            .where(Reservation.borrower_id == borrower_id)
            .order_by(Reservation.date_debut.desc(), Reservation.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).unique())

    def has_active_overlap(
        self,
        *,
        item_id: int,
        date_debut: date,
        date_fin: date,
    ) -> bool:
        statement = (
            select(Reservation.id)
            .where(
                Reservation.item_id == item_id,
                Reservation.statut == "active",
                Reservation.date_debut < date_fin,
                Reservation.date_fin > date_debut,
            )
            .limit(1)
        )
        return self.db.scalar(statement) is not None

    def add(self, reservation: Reservation) -> Reservation:
        self.db.add(reservation)
        self.db.flush()
        return self.get(reservation.id) or reservation

    def save(self, reservation: Reservation) -> Reservation:
        self.db.flush()
        return self.get(reservation.id) or reservation
