from decimal import Decimal

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, selectinload

from app.models.item import Item
from app.models.reservation import Reservation
from app.models.review import Review
from app.models.tag import Tag


class ItemRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def _read_statement(self) -> Select[tuple[Item, float | None, int]]:
        average_rating = (
            select(func.avg(Review.note))
            .join(Reservation, Reservation.id == Review.reservation_id)
            .where(Reservation.item_id == Item.id)
            .scalar_subquery()
        )
        review_count = (
            select(func.count(Review.id))
            .join(Reservation, Reservation.id == Review.reservation_id)
            .where(Reservation.item_id == Item.id)
            .scalar_subquery()
        )
        return select(Item, average_rating, review_count).options(
            selectinload(Item.owner),
            selectinload(Item.tags),
        )

    def get_for_read(self, item_id: int) -> tuple[Item, float | None, int] | None:
        statement = self._read_statement().where(Item.id == item_id)
        row = self.db.execute(statement).first()
        if row is None:
            return None
        item, average_rating, review_count = row
        return item, average_rating, review_count

    def list_for_read(
        self,
        *,
        skip: int,
        limit: int,
        query: str | None,
        available: bool | None,
        tag: str | None,
        minimum_price: Decimal | None,
        maximum_price: Decimal | None,
    ) -> list[tuple[Item, float | None, int]]:
        statement = self._read_statement()
        if query:
            statement = statement.where(Item.titre.ilike(f"%{query}%"))
        if available is not None:
            statement = statement.where(Item.disponible.is_(available))
        if tag:
            statement = statement.where(
                Item.tags.any(Tag.label == tag.strip().lower())
            )
        if minimum_price is not None:
            statement = statement.where(Item.tarif_jour >= minimum_price)
        if maximum_price is not None:
            statement = statement.where(Item.tarif_jour <= maximum_price)
        statement = statement.order_by(Item.created_at.desc(), Item.id.desc())
        statement = statement.offset(skip).limit(limit)
        return [
            (item, average_rating, review_count)
            for item, average_rating, review_count in self.db.execute(statement)
        ]

    def maximum_available_price(self) -> Decimal | None:
        statement = select(func.max(Item.tarif_jour)).where(Item.disponible.is_(True))
        return self.db.scalar(statement)

    def list_for_owner_read(
        self,
        *,
        owner_id: int,
        skip: int,
        limit: int,
    ) -> list[tuple[Item, float | None, int]]:
        statement = (
            self._read_statement()
            .where(Item.owner_id == owner_id)
            .order_by(Item.created_at.desc(), Item.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return [
            (item, average_rating, review_count)
            for item, average_rating, review_count in self.db.execute(statement)
        ]

    def add(self, item: Item) -> Item:
        self.db.add(item)
        self.db.flush()
        self.db.refresh(item)
        return item

    def delete(self, item: Item) -> None:
        self.db.delete(item)
        self.db.flush()

    def save(self, item: Item) -> Item:
        self.db.flush()
        return item
