from app.core.exceptions import AccessDenied, BusinessConflict, ResourceNotFound
from app.models.waitlist_entry import WaitlistEntry
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.waitlist import WaitlistRepository
from app.schemas.waitlist import WaitlistCreate, WaitlistRead


class WaitlistService:
    def __init__(
        self,
        waitlist: WaitlistRepository,
        items: ItemRepository,
        reservations: ReservationRepository,
    ) -> None:
        self.waitlist = waitlist
        self.items = items
        self.reservations = reservations

    def create(
        self,
        payload: WaitlistCreate,
        *,
        user_id: int,
    ) -> WaitlistRead:
        item = self.items.get(payload.item_id)
        if item is None:
            raise ResourceNotFound(f"Item {payload.item_id} introuvable.")
        if item.owner_id == user_id:
            raise AccessDenied("Vous ne pouvez pas suivre votre propre matériel.")
        if not item.disponible:
            raise BusinessConflict("Ce matériel n'est pas disponible.")
        if not self.reservations.has_active_overlap(
            item_id=payload.item_id,
            date_debut=payload.date_debut,
            date_fin=payload.date_fin,
        ):
            raise BusinessConflict("Ce créneau est libre. Vous pouvez le réserver directement.")
        if self.waitlist.has_exact_entry(
            user_id=user_id,
            item_id=payload.item_id,
            date_debut=payload.date_debut,
            date_fin=payload.date_fin,
        ):
            raise BusinessConflict("Vous suivez déjà ce créneau.")

        entry = self.waitlist.add(
            user_id=user_id,
            item_id=payload.item_id,
            date_debut=payload.date_debut,
            date_fin=payload.date_fin,
        )
        return self._to_read(entry, available_now=False)

    def list_for_user(self, user_id: int) -> list[WaitlistRead]:
        return [
            self._to_read(entry, available_now=available)
            for entry, available in self.waitlist.list_for_user(user_id)
        ]

    def delete(self, entry_id: int, *, user_id: int) -> None:
        entry = self.waitlist.get(entry_id)
        if entry is None:
            raise ResourceNotFound(f"Inscription {entry_id} introuvable.")
        if entry.user_id != user_id:
            raise AccessDenied("Vous ne pouvez pas annuler cette inscription.")
        self.waitlist.delete(entry)

    @staticmethod
    def _to_read(entry: WaitlistEntry, *, available_now: bool) -> WaitlistRead:
        return WaitlistRead.model_validate(entry).model_copy(
            update={"available_now": available_now}
        )
