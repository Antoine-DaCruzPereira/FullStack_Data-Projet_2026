from datetime import date, timedelta

from app.core.security import create_access_token
from app.models import Item, Reservation, Review, User
from app.repositories.badge import BadgeRepository
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.review import ReviewRepository
from app.schemas.review import ReviewCreate
from app.services.badge import BadgeService
from app.services.review import ReviewService


def _create_item(client, owner_id: int, title: str) -> dict:
    client.headers["Authorization"] = f"Bearer {create_access_token(owner_id)}"
    response = client.post(
        "/items",
        json={"titre": title, "tarif_jour": "5.00"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def _create_reservation(
    client,
    borrower_id: int,
    item_id: int,
    date_debut: str,
    date_fin: str,
) -> dict:
    client.headers["Authorization"] = f"Bearer {create_access_token(borrower_id)}"
    response = client.post(
        "/reservations",
        json={
            "item_id": item_id,
            "date_debut": date_debut,
            "date_fin": date_fin,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def _finish_reservation(client, reservation_id: int, owner_id: int) -> None:
    client.headers["Authorization"] = f"Bearer {create_access_token(owner_id)}"
    response = client.patch(
        f"/reservations/{reservation_id}",
        json={"statut": "terminee"},
    )
    assert response.status_code == 200, response.text


def _badges_by_code(client, user_id: int) -> dict[str, dict]:
    client.headers["Authorization"] = f"Bearer {create_access_token(user_id)}"
    response = client.get("/badges/me")
    assert response.status_code == 200, response.text
    return {badge["code"]: badge for badge in response.json()}


def test_badges_award_completed_roles_and_thresholds(client, alice, bob, chloe) -> None:
    item = _create_item(client, alice.id, "Projecteur")
    date_ranges = [
        ("2027-05-01", "2027-05-03"),
        ("2027-05-04", "2027-05-06"),
        ("2027-05-07", "2027-05-09"),
    ]
    reservations = [
        _create_reservation(client, bob.id, item["id"], start, end)
        for start, end in date_ranges
    ]
    for reservation in reservations:
        _finish_reservation(client, reservation["id"], alice.id)

    tripod = _create_item(client, chloe.id, "Trépied")
    borrow_dates = [
        ("2027-05-10", "2027-05-12"),
        ("2027-05-13", "2027-05-15"),
        ("2027-05-16", "2027-05-18"),
    ]
    alice_borrows = [
        _create_reservation(client, alice.id, tripod["id"], start, end)
        for start, end in borrow_dates
    ]
    for reservation in alice_borrows:
        _finish_reservation(client, reservation["id"], chloe.id)

    alice_badges = _badges_by_code(client, alice.id)
    bob_badges = _badges_by_code(client, bob.id)

    original_badges = {
        "first_contribution",
        "regular_lender",
        "regular_borrower",
        "versatile_member",
    }
    assert all(alice_badges[code]["earned"] for code in original_badges)
    assert all(alice_badges[code]["earned_at"] is not None for code in original_badges)
    assert alice_badges["regular_lender"]["progress"] == 3
    assert alice_badges["regular_borrower"]["progress"] == 3
    assert alice_badges["versatile_member"]["progress"] == 1
    assert alice_badges["experienced_lender"]["earned"] is False
    assert alice_badges["experienced_lender"]["target"] == 100
    assert alice_badges["experienced_borrower"]["earned"] is False
    assert alice_badges["appreciated_lender"]["earned"] is False
    assert bob_badges["first_contribution"]["earned"] is True
    assert bob_badges["regular_borrower"]["earned"] is True
    assert bob_badges["regular_lender"]["earned"] is False
    assert bob_badges["versatile_member"]["earned"] is False
    assert original_badges.issubset(alice_badges)


def test_cancelled_reservation_does_not_award_badges(client, alice, bob) -> None:
    item = _create_item(client, alice.id, "Micro")
    reservation = _create_reservation(
        client,
        bob.id,
        item["id"],
        "2027-06-01",
        "2027-06-03",
    )
    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    cancelled = client.patch(
        f"/reservations/{reservation['id']}",
        json={"statut": "annulee"},
    )
    assert cancelled.status_code == 200

    badges = _badges_by_code(client, bob.id)
    assert not any(badge["earned"] for badge in badges.values())
    assert badges["first_contribution"]["progress"] == 0


def test_experienced_lender_requires_one_hundred_completed_loans(
    db,
    alice,
    bob,
) -> None:
    item = Item(
        owner_id=alice.id,
        titre="Projecteur",
        tarif_jour=5,
    )
    db.add(item)
    db.flush()
    start = date(2027, 1, 1)
    db.add_all(
        [
            Reservation(
                item_id=item.id,
                borrower_id=bob.id,
                date_debut=start + timedelta(days=index * 2),
                date_fin=start + timedelta(days=index * 2 + 1),
                statut="terminee",
            )
            for index in range(99)
        ]
    )
    db.flush()

    badges = BadgeService(BadgeRepository(db))
    badges.award_eligible_for_user(alice.id)
    progress = next(
        badge
        for badge in badges.list_for_user(alice.id)
        if badge.code == "experienced_lender"
    )
    assert progress.progress == 99
    assert not progress.earned

    db.add(
        Reservation(
            item_id=item.id,
            borrower_id=bob.id,
            date_debut=start + timedelta(days=198),
            date_fin=start + timedelta(days=199),
            statut="terminee",
        )
    )
    db.flush()
    badges.award_eligible_for_user(alice.id)

    earned = next(
        badge
        for badge in badges.list_for_user(alice.id)
        if badge.code == "experienced_lender"
    )
    assert earned.progress == 100
    assert earned.earned


def test_appreciated_lender_requires_review_count_and_distinct_reviewers(
    db,
    alice,
) -> None:
    item = Item(
        owner_id=alice.id,
        titre="Appareil photo",
        tarif_jour=5,
    )
    db.add(item)
    db.flush()
    reviewers = [
        User(
            email=f"reviewer-{index}@example.com",
            password_hash="fixture-hash",
            display_name=f"Reviewer {index}",
        )
        for index in range(80)
    ]
    db.add_all(reviewers)
    db.flush()
    reviewer_ids = [reviewer.id for reviewer in reviewers]
    start = date(2027, 3, 1)
    reservations = []
    for index in range(100):
        borrower_id = reviewer_ids[index] if index < 79 else reviewer_ids[0]
        reservations.append(
            Reservation(
                item_id=item.id,
                borrower_id=borrower_id,
                date_debut=start + timedelta(days=index * 2),
                date_fin=start + timedelta(days=index * 2 + 1),
                statut="terminee",
            )
        )
    db.add_all(reservations)
    db.flush()
    db.add_all(
        [
            Review(
                reservation_id=reservation.id,
                note=5,
            )
            for reservation in reservations
        ]
    )
    db.flush()

    badge_service = BadgeService(BadgeRepository(db))
    badge_service.award_eligible_for_user(alice.id)
    appreciated = next(
        badge
        for badge in badge_service.list_for_user(alice.id)
        if badge.code == "appreciated_lender"
    )
    assert appreciated.progress == 100
    assert not appreciated.earned

    final_reservation = Reservation(
        item_id=item.id,
        borrower_id=reviewer_ids[79],
        date_debut=start + timedelta(days=200),
        date_fin=start + timedelta(days=201),
        statut="terminee",
    )
    db.add(final_reservation)
    db.flush()
    review_service = ReviewService(
        ReviewRepository(db),
        ReservationRepository(db),
        ItemRepository(db),
        badge_service,
    )
    review_service.create(
        final_reservation.id,
        ReviewCreate(note=5),
        current_user_id=reviewer_ids[79],
    )

    earned = next(
        badge
        for badge in badge_service.list_for_user(alice.id)
        if badge.code == "appreciated_lender"
    )
    assert earned.earned
