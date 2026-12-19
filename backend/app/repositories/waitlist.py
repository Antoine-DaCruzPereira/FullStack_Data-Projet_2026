from datetime import date

from sqlalchemy import and_, delete, exists, select
from sqlalchemy.orm import Session, joinedload

from app.models.item import Item
from app.models.reservation import Reservation
from app.models.waitlist_entry import WaitlistEntry


class WaitlistRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_user(self, user_id: int) -> list[tuple[WaitlistEntry, bool]]:
        overlapping_reservation = exists(
            select(Reservation.id).where(
                Reservation.item_id == WaitlistEntry.item_id,
                Reservation.statut == "active",
                Reservation.date_debut < WaitlistEntry.date_fin,
                Reservation.date_fin > WaitlistEntry.date_debut,
            )
        )
        slot_available = and_(Item.disponible.is_(True), ~overlapping_reservation)
        statement = (
            select(WaitlistEntry, slot_available)
            .join(WaitlistEntry.item)
            .options(joinedload(WaitlistEntry.item).joinedload(Item.owner))
            .where(WaitlistEntry.user_id == user_id)
            .order_by(WaitlistEntry.created_at.desc(), WaitlistEntry.id.desc())
        )
        return [
            (entry, bool(available))
            for entry, available in self.db.execute(statement)
        ]

    def has_exact_entry(
        self,
        *,
        user_id: int,
        item_id: int,
        date_debut: date,
        date_fin: date,
    ) -> bool:
        statement = select(WaitlistEntry.id).where(
            WaitlistEntry.user_id == user_id,
            WaitlistEntry.item_id == item_id,
            WaitlistEntry.date_debut == date_debut,
            WaitlistEntry.date_fin == date_fin,
        )
        return self.db.scalar(statement) is not None

    def get(self, entry_id: int) -> WaitlistEntry | None:
        statement = (
            select(WaitlistEntry)
            .options(joinedload(WaitlistEntry.item).joinedload(Item.owner))
            .where(WaitlistEntry.id == entry_id)
        )
        return self.db.scalar(statement)

    def add(
        self,
        *,
        user_id: int,
        item_id: int,
        date_debut: date,
        date_fin: date,
    ) -> WaitlistEntry:
        entry = WaitlistEntry(
            user_id=user_id,
            item_id=item_id,
            date_debut=date_debut,
            date_fin=date_fin,
        )
        self.db.add(entry)
        self.db.flush()
        return self.get(entry.id) or entry

    def delete(self, entry: WaitlistEntry) -> None:
        self.db.delete(entry)
        self.db.flush()

    def delete_overlapping_for_user(
        self,
        *,
        user_id: int,
        item_id: int,
        date_debut: date,
        date_fin: date,
    ) -> None:
        statement = delete(WaitlistEntry).where(
            WaitlistEntry.user_id == user_id,
            WaitlistEntry.item_id == item_id,
            WaitlistEntry.date_debut < date_fin,
            WaitlistEntry.date_fin > date_debut,
        )
        self.db.execute(statement)
