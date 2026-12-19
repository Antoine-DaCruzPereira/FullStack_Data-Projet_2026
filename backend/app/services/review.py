from app.core.exceptions import AccessDenied, BusinessConflict, ResourceNotFound
from app.models.review import Review
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.review import ReviewRepository
from app.schemas.review import ReviewCreate


class ReviewService:
    def __init__(
        self,
        reviews: ReviewRepository,
        reservations: ReservationRepository,
        items: ItemRepository,
    ) -> None:
        self.reviews = reviews
        self.reservations = reservations
        self.items = items

    def create(
        self,
        reservation_id: int,
        payload: ReviewCreate,
        *,
        current_user_id: int,
    ) -> Review:
        reservation = self.reservations.get(reservation_id)
        if reservation is None:
            raise ResourceNotFound(f"Réservation {reservation_id} introuvable.")
        if reservation.borrower_id != current_user_id:
            raise AccessDenied("Seul l'emprunteur peut laisser un avis.")
        if reservation.statut != "terminee":
            raise BusinessConflict("Un avis est possible uniquement après la fin du prêt.")
        if self.reviews.get_for_reservation(reservation_id) is not None:
            raise BusinessConflict("Cette réservation a déjà reçu un avis.")
        return self.reviews.add(
            Review(
                reservation_id=reservation_id,
                note=payload.note,
                commentaire=payload.commentaire,
            )
        )

    def list_for_item(self, item_id: int, *, skip: int, limit: int) -> list[Review]:
        if self.items.get(item_id) is None:
            raise ResourceNotFound(f"Item {item_id} introuvable.")
        return self.reviews.list_for_item(item_id, skip=skip, limit=limit)
