from datetime import date

import pytest

from app.core.security import create_access_token
from app.models.item import Item


def _create_item(client, owner_id: int) -> dict:
    client.headers["Authorization"] = f"Bearer {create_access_token(owner_id)}"
    response = client.post(
        "/items",
        json={"titre": "Tente", "tarif_jour": "12.00"},
    )
    assert response.status_code == 201, response.text
    return response.json()


@pytest.mark.parametrize(
    ("date_debut", "date_fin", "expected_status"),
    [
        ("2026-10-01", "2026-10-08", 201),
        ("2026-10-05", "2026-10-10", 201),
        ("2026-10-08", "2026-10-12", 409),
        ("2026-10-14", "2026-10-18", 409),
        ("2026-10-15", "2026-10-20", 201),
        ("2026-10-08", "2026-10-17", 409),
    ],
)
def test_overlap_boundaries(
    client,
    alice,
    bob,
    date_debut: str,
    date_fin: str,
    expected_status: int,
) -> None:
    item = _create_item(client, alice.id)
    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    existing = client.post(
        "/reservations",
        json={
            "item_id": item["id"],
            "date_debut": "2026-10-10",
            "date_fin": "2026-10-15",
        },
    )
    assert existing.status_code == 201

    candidate = client.post(
        "/reservations",
        json={
            "item_id": item["id"],
            "date_debut": date_debut,
            "date_fin": date_fin,
        },
    )

    assert candidate.status_code == expected_status, candidate.text


def test_reservation_validation_ownership_and_status_rules(client, alice, bob, chloe) -> None:
    item = _create_item(client, alice.id)
    client.headers["Authorization"] = f"Bearer {create_access_token(alice.id)}"
    own_item = client.post(
        "/reservations",
        json={
            "item_id": item["id"],
            "date_debut": "2026-10-01",
            "date_fin": "2026-10-03",
        },
    )
    assert own_item.status_code == 409

    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    invalid_dates = client.post(
        "/reservations",
        json={
            "item_id": item["id"],
            "date_debut": "2026-10-03",
            "date_fin": "2026-10-01",
        },
    )
    assert invalid_dates.status_code == 422
    reservation = client.post(
        "/reservations",
        json={
            "item_id": item["id"],
            "date_debut": "2026-10-01",
            "date_fin": "2026-10-03",
        },
    )
    assert reservation.status_code == 201
    reservation_id = reservation.json()["id"]

    client.headers["Authorization"] = f"Bearer {create_access_token(chloe.id)}"
    assert client.get(f"/reservations/{reservation_id}").status_code == 403
    assert client.patch(
        f"/reservations/{reservation_id}",
        json={"statut": "annulee"},
    ).status_code == 403

    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    assert client.patch(
        f"/reservations/{reservation_id}",
        json={"statut": "annulee"},
    ).status_code == 200
    assert client.patch(
        f"/reservations/{reservation_id}",
        json={"statut": "annulee"},
    ).status_code == 409
    assert client.post(
        "/reservations",
        json={
            "item_id": 999,
            "date_debut": "2026-10-01",
            "date_fin": "2026-10-03",
        },
    ).status_code == 404


def test_reservation_owner_can_finish_for_borrower_review(client, db, alice, bob) -> None:
    item = _create_item(client, alice.id)
    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    reservation = client.post(
        "/reservations",
        json={
            "item_id": item["id"],
            "date_debut": "2026-10-01",
            "date_fin": "2026-10-03",
        },
    ).json()

    assert client.patch(
        f"/reservations/{reservation['id']}",
        json={"statut": "terminee"},
    ).status_code == 403
    client.headers["Authorization"] = f"Bearer {create_access_token(alice.id)}"
    finished = client.patch(
        f"/reservations/{reservation['id']}",
        json={"statut": "terminee"},
    )

    assert finished.status_code == 200
    assert finished.json()["statut"] == "terminee"
    assert client.get("/reservations").status_code == 200
    assert date.fromisoformat(finished.json()["date_fin"]) == date(2026, 10, 3)


def test_my_reservations_contains_only_the_authenticated_borrowers_bookings(
    client,
    alice,
    bob,
) -> None:
    alice_item = _create_item(client, alice.id)
    bob_item = _create_item(client, bob.id)

    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    bob_booking = client.post(
        "/reservations",
        json={
            "item_id": alice_item["id"],
            "date_debut": "2026-10-01",
            "date_fin": "2026-10-03",
        },
    )
    assert bob_booking.status_code == 201

    client.headers["Authorization"] = f"Bearer {create_access_token(alice.id)}"
    alice_booking = client.post(
        "/reservations",
        json={
            "item_id": bob_item["id"],
            "date_debut": "2026-10-04",
            "date_fin": "2026-10-06",
        },
    )
    assert alice_booking.status_code == 201

    alice_bookings = client.get("/reservations/me")
    assert alice_bookings.status_code == 200
    assert [booking["id"] for booking in alice_bookings.json()] == [
        alice_booking.json()["id"]
    ]
    assert [booking["item"]["id"] for booking in alice_bookings.json()] == [
        bob_item["id"]
    ]

    related_reservations = client.get("/reservations")
    assert {booking["id"] for booking in related_reservations.json()} == {
        bob_booking.json()["id"],
        alice_booking.json()["id"],
    }

    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    assert [
        booking["id"] for booking in client.get("/reservations/me").json()
    ] == [bob_booking.json()["id"]]


def test_my_reservations_requires_authentication(client) -> None:
    assert client.get("/reservations/me").status_code == 401
