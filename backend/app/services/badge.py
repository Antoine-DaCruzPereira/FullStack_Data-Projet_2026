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
    minimum_average: float | None = None
    minimum_metric: str | None = None
    minimum_value: int = 0
    minimum_rating: int | None = None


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
    BadgeDefinition(
        code="experienced_lender",
        name="Prêteur expérimenté",
        description="Terminer 100 prêts comme propriétaire du matériel.",
        target=100,
        progress_key="lender",
    ),
    BadgeDefinition(
        code="confirmed_lender",
        name="Prêteur confirmé",
        description="Terminer 250 prêts avec au moins 150 emprunteurs différents.",
        target=250,
        progress_key="lender",
        minimum_metric="distinct_borrowers",
        minimum_value=150,
    ),
    BadgeDefinition(
        code="community_pillar",
        name="Pilier du partage",
        description="Terminer 750 prêts comme propriétaire du matériel.",
        target=750,
        progress_key="lender",
    ),
    BadgeDefinition(
        code="experienced_borrower",
        name="Emprunteur expérimenté",
        description="Terminer 100 emprunts auprès d'au moins 50 prêteurs différents.",
        target=100,
        progress_key="borrower",
        minimum_metric="distinct_lenders",
        minimum_value=50,
    ),
    BadgeDefinition(
        code="confirmed_borrower",
        name="Emprunteur confirmé",
        description="Terminer 250 emprunts auprès d'au moins 100 prêteurs différents.",
        target=250,
        progress_key="borrower",
        minimum_metric="distinct_lenders",
        minimum_value=100,
    ),
    BadgeDefinition(
        code="trusted_network",
        name="Réseau de partage",
        description="Prêter à 200 emprunteurs différents sur des prêts terminés.",
        target=200,
        progress_key="distinct_borrowers",
    ),
    BadgeDefinition(
        code="tag_explorer",
        name="Explorateur de matériel",
        description="Emprunter du matériel portant 50 tags différents.",
        target=50,
        progress_key="borrower_tags",
    ),
    BadgeDefinition(
        code="tag_specialist",
        name="Spécialiste d'un univers",
        description="Terminer 200 emprunts de matériel portant le même tag.",
        target=200,
        progress_key="max_borrower_tag_completions",
    ),
    BadgeDefinition(
        code="appreciated_lender",
        name="Prêteur apprécié",
        description="Obtenir 100 avis, une moyenne d'au moins 4,7/5 et 80 emprunteurs différents.",
        target=100,
        progress_key="reviews",
        minimum_average=4.7,
        minimum_metric="review_partners",
        minimum_value=80,
    ),
    BadgeDefinition(
        code="confirmed_reputation",
        name="Réputation confirmée",
        description="Obtenir 250 avis, une moyenne d'au moins 4,8/5 et 150 emprunteurs différents.",
        target=250,
        progress_key="reviews",
        minimum_average=4.8,
        minimum_metric="review_partners",
        minimum_value=150,
    ),
    BadgeDefinition(
        code="lasting_trust",
        name="Confiance durable",
        description="Obtenir 500 avis, une moyenne d'au moins 4,7/5 et 250 emprunteurs différents.",
        target=500,
        progress_key="reviews",
        minimum_average=4.7,
        minimum_metric="review_partners",
        minimum_value=250,
    ),
    BadgeDefinition(
        code="no_bad_surprises",
        name="Sans mauvaise surprise",
        description="Obtenir 2 000 avis, une moyenne d'au moins 4,8/5 et aucune note sous 3/5.",
        target=2000,
        progress_key="reviews",
        minimum_average=4.8,
        minimum_rating=3,
    ),
    BadgeDefinition(
        code="popular_item",
        name="Matériel plébiscité",
        description="Avoir une annonce avec 1 000 avis, une moyenne de 4,8/5 et 800 emprunteurs différents.",
        target=1,
        progress_key="qualified_items",
    ),
    BadgeDefinition(
        code="recognized_catalog",
        name="Catalogue reconnu",
        description="Avoir 3 annonces atteignant chacune 1 000 avis, 4,8/5 et 800 emprunteurs différents.",
        target=3,
        progress_key="qualified_items",
    ),
    BadgeDefinition(
        code="engaged_member",
        name="Membre engagé",
        description="Contribuer à 1 000 prêts et emprunts terminés.",
        target=1000,
        progress_key="total",
    ),
)


class BadgeService:
    def __init__(self, badges: BadgeRepository) -> None:
        self.badges = badges

    def award_for_completed_reservation(self, reservation: Reservation) -> None:
        user_ids = {reservation.borrower_id, reservation.item.owner_id}
        for user_id in user_ids:
            self.award_eligible_for_user(user_id)

    def list_for_user(self, user_id: int) -> list[BadgeRead]:
        metrics = self.badges.metrics_for_user(user_id)
        awards = {badge.badge_code: badge for badge in self.badges.list_for_user(user_id)}
        return [
            BadgeRead(
                code=definition.code,
                name=definition.name,
                description=definition.description,
                progress=min(metrics[definition.progress_key], definition.target),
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

    def award_eligible_for_user(self, user_id: int) -> None:
        metrics = self.badges.metrics_for_user(user_id)
        existing_codes = self.badges.badge_codes_for_user(user_id)
        for definition in BADGES:
            if (
                self._is_eligible(definition, metrics)
                and definition.code not in existing_codes
            ):
                self.badges.add(user_id=user_id, badge_code=definition.code)

    @staticmethod
    def _is_eligible(
        definition: BadgeDefinition,
        metrics: dict[str, int | float],
    ) -> bool:
        if metrics[definition.progress_key] < definition.target:
            return False
        if (
            definition.minimum_average is not None
            and metrics["review_average"] < definition.minimum_average
        ):
            return False
        if (
            definition.minimum_metric is not None
            and metrics[definition.minimum_metric] < definition.minimum_value
        ):
            return False
        if (
            definition.minimum_rating is not None
            and metrics["minimum_review"] < definition.minimum_rating
        ):
            return False
        return True
