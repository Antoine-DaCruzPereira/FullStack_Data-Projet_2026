from dataclasses import dataclass

from app.models.reservation import Reservation
from app.repositories.badge import BadgeRepository
from app.schemas.badge import BadgeRead


@dataclass(frozen=True)
class BadgeDefinition:
    code: str
    name: str
    description: str
    target: int
    progress_key: str


BADGES = (
    BadgeDefinition(
        code="first_contribution",
        name="Première contribution",
        description="Terminer un prêt ou un emprunt.",
        target=1,
        progress_key="total",
    ),
    BadgeDefinition(
        code="regular_lender",
        name="Prêteur régulier",
        description="Terminer trois prêts comme propriétaire du matériel.",
        target=3,
        progress_key="lender",
    ),
    BadgeDefinition(
        code="regular_borrower",
        name="Emprunteur régulier",
        description="Terminer trois emprunts.",
        target=3,
        progress_key="borrower",
    ),
    BadgeDefinition(
        code="versatile_member",
        name="Polyvalent",
        description="Terminer au moins un prêt et un emprunt.",
        target=1,
        progress_key="versatile",
    ),
)


class BadgeService:
    def __init__(self, badges: BadgeRepository) -> None:
        self.badges = badges

    def award_for_completed_reservation(self, reservation: Reservation) -> None:
        user_ids = {reservation.borrower_id, reservation.item.owner_id}
        for user_id in user_ids:
            self._award_eligible(user_id)

    def list_for_user(self, user_id: int) -> list[BadgeRead]:
        counts = self._counts(user_id)
        awards = {badge.badge_code: badge for badge in self.badges.list_for_user(user_id)}
        return [
            BadgeRead(
                code=definition.code,
                name=definition.name,
                description=definition.description,
                progress=min(counts[definition.progress_key], definition.target),
                target=definition.target,
                earned=definition.code in awards,
                earned_at=(
                    awards[definition.code].earned_at
                    if definition.code in awards
                    else None
                ),
            )
            for definition in BADGES
        ]

    def _award_eligible(self, user_id: int) -> None:
        counts = self._counts(user_id)
        for definition in BADGES:
            if (
                counts[definition.progress_key] >= definition.target
                and not self.badges.has_badge(
                    user_id=user_id,
                    badge_code=definition.code,
                )
            ):
                self.badges.add(user_id=user_id, badge_code=definition.code)

    def _counts(self, user_id: int) -> dict[str, int]:
        as_borrower = self.badges.completed_as_borrower(user_id)
        as_lender = self.badges.completed_as_lender(user_id)
        return {
            "borrower": as_borrower,
            "lender": as_lender,
            "total": as_borrower + as_lender,
            "versatile": int(as_borrower > 0 and as_lender > 0),
        }
