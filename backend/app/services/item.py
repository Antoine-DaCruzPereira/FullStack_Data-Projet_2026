from decimal import Decimal

from app.core.exceptions import AccessDenied, ResourceNotFound
from app.models.item import Item
from app.repositories.item import ItemRepository
from app.repositories.tag import TagRepository
from app.schemas.item import ItemCreate, ItemFilterOptions, ItemRead, ItemUpdate


class ItemService:
    def __init__(self, items: ItemRepository, tags: TagRepository) -> None:
        self.items = items
        self.tags = tags

    @staticmethod
    def _to_read(row: tuple[Item, float | None, int]) -> ItemRead:
        item, average_rating, review_count = row
        return ItemRead.model_validate(item).model_copy(
            update={
                "average_rating": float(average_rating) if average_rating is not None else None,
                "review_count": review_count,
            }
        )

    def list_for_owner(
        self,
        *,
        owner_id: int,
        skip: int,
        limit: int,
    ) -> list[ItemRead]:
        return [
            self._to_read(row)
            for row in self.items.list_for_owner_read(
                owner_id=owner_id,
                skip=skip,
                limit=limit,
            )
        ]

    def list(
        self,
        *,
        skip: int,
        limit: int,
        query: str | None,
        available: bool | None,
        tag: str | None,
        minimum_price: Decimal | None,
        maximum_price: Decimal | None,
    ) -> list[ItemRead]:
        return [
            self._to_read(row)
            for row in self.items.list_for_read(
                skip=skip,
                limit=limit,
                query=query,
                available=available,
                tag=tag,
                minimum_price=minimum_price,
                maximum_price=maximum_price,
            )
        ]

    def filter_options(self) -> ItemFilterOptions:
        return ItemFilterOptions(
            tags=[tag.label for tag in self.tags.list_for_catalog()],
            maximum_available_price=self.items.maximum_available_price(),
        )

    def get(self, item_id: int) -> ItemRead:
        row = self.items.get_for_read(item_id)
        if row is None:
            raise ResourceNotFound(f"Item {item_id} introuvable.")
        return self._to_read(row)

    def create(self, payload: ItemCreate, *, owner_id: int) -> ItemRead:
        item = Item(
            owner_id=owner_id,
            titre=payload.titre,
            description=payload.description,
            tarif_jour=payload.tarif_jour,
            disponible=payload.disponible,
            tags=self.tags.get_or_create_many(payload.tags),
        )
        self.items.add(item)
        return self.get(item.id)

    def update(
        self,
        item_id: int,
        payload: ItemUpdate,
        *,
        current_user_id: int,
    ) -> ItemRead:
        item = self._owned_item(item_id, current_user_id)
        values = payload.model_dump(exclude_unset=True)
        if "tags" in values:
            item.tags = self.tags.get_or_create_many(values.pop("tags"))
        for field, value in values.items():
            setattr(item, field, value)
        self.items.save(item)
        return self.get(item_id)

    def delete(self, item_id: int, *, current_user_id: int) -> None:
        item = self._owned_item(item_id, current_user_id)
        self.items.delete(item)

    def _owned_item(self, item_id: int, current_user_id: int) -> Item:
        item = self.items.get(item_id)
        if item is None:
            raise ResourceNotFound(f"Item {item_id} introuvable.")
        if item.owner_id != current_user_id:
            raise AccessDenied("Vous n'êtes pas le propriétaire de ce matériel.")
        return item
