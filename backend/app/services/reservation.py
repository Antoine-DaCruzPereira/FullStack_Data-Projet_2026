from datetime import date

from app.core.exceptions import AccessDenied, BusinessConflict, ResourceNotFound
from app.models.reservation import Reservation
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.waitlist import WaitlistRepository
from app.services.badge import BadgeService


class ReservationService:
    def __init__(
        self,
        reservations: ReservationRepository,
        items: ItemRepository,
        waitlist: WaitlistRepository,
        badges: BadgeService,
    ) -> None:
        self.reservations = reservations
        self.items = items
        self.waitlist = waitlist
        self.badges = badges

    def create(
        self,
        *,
        item_id: int,
        borrower_id: int,
        date_debut: date,
        date_fin: date,
    ) -> Reservation:
        item = self.items.get(item_id)
        if item is None:
            raise ResourceNotFound(f"Item {item_id} introuvable.")
        if item.owner_id == borrower_id:
            raise BusinessConflict("Vous ne pouvez pas réserver votre propre matériel.")
        if not item.disponible:
            raise BusinessConflict("Ce matériel n'est pas disponible.")
        if self.reservations.has_active_overlap(
            item_id=item_id,
            date_debut=date_debut,
            date_fin=date_fin,
        ):
            raise BusinessConflict("Ce créneau est déjà réservé.")
        reservation = self.reservations.add(
            Reservation(
                item_id=item_id,
                borrower_id=borrower_id,
                date_debut=date_debut,
                date_fin=date_fin,
                statut="active",
            )
        )
        self.waitlist.delete_overlapping_for_user(
            user_id=borrower_id,
            item_id=item_id,
            date_debut=date_debut,
            date_fin=date_fin,
        )
        return reservation

    def list_for_user(
        self,
        *,
        user_id: int,
        item_id: int | None,
        skip: int,
        limit: int,
    ) -> list[Reservation]:
        return self.reservations.list_for_user(
            user_id=user_id,
            item_id=item_id,
            skip=skip,
            limit=limit,
        )

    def list_for_borrower(
        self,
        *,
        borrower_id: int,
        skip: int,
        limit: int,
    ) -> list[Reservation]:
        return self.reservations.list_for_borrower(
            borrower_id=borrower_id,
            skip=skip,
            limit=limit,
        )

    def get(self, reservation_id: int, *, user_id: int) -> Reservation:
        reservation = self.reservations.get(reservation_id)
        if reservation is None:
            raise ResourceNotFound(f"Réservation {reservation_id} introuvable.")
        self._ensure_related_user(reservation, user_id)
        return reservation

    def update_status(
        self,
        reservation_id: int,
        *,
        status: str,
        current_user_id: int,
    ) -> Reservation:
        reservation = self.reservations.get(reservation_id)
        if reservation is None:
            raise ResourceNotFound(f"Réservation {reservation_id} introuvable.")
        if reservation.statut != "active":
            raise BusinessConflict("Seule une réservation active peut changer de statut.")
        if status == "annulee":
            self._ensure_related_user(reservation, current_user_id)
        elif status == "terminee":
            if reservation.item.owner_id != current_user_id:
                raise AccessDenied("Seul le propriétaire du matériel peut terminer le prêt.")
        else:
            raise BusinessConflict("Statut de réservation non pris en charge.")
        reservation.statut = status
        saved = self.reservations.save(reservation)
        if status == "terminee":
            self.badges.award_for_completed_reservation(saved)
        return saved

    @staticmethod
    def _ensure_related_user(reservation: Reservation, user_id: int) -> None:
        if reservation.borrower_id != user_id and reservation.item.owner_id != user_id:
            raise AccessDenied("Vous ne pouvez pas consulter cette réservation.")
