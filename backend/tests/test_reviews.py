from datetime import date

from app.core.security import create_access_token
from app.models.item import Item
from app.models.reservation import Reservation


def test_review_rules_and_item_rating_summary(client, db, alice, bob, chloe) -> None:
    item = Item(
        owner_id=alice.id,
        titre="Appareil photo",
        tarif_jour=20,
        disponible=True,
    )
    db.add(item)
    db.flush()
    first = Reservation(
        item_id=item.id,
        borrower_id=bob.id,
        date_debut=date(2026, 9, 1),
        date_fin=date(2026, 9, 3),
        statut="terminee",
    )
    second = Reservation(
        item_id=item.id,
        borrower_id=chloe.id,
        date_debut=date(2026, 9, 5),
        date_fin=date(2026, 9, 7),
        statut="terminee",
    )
    db.add_all([first, second])
    db.flush()

    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    created = client.post(
        f"/reservations/{first.id}/reviews",
        json={"note": 5, "commentaire": "Très bon matériel."},
    )
    assert created.status_code == 201, created.text
    assert client.post(
        f"/reservations/{first.id}/reviews",
        json={"note": 4},
    ).status_code == 409
    assert client.post(
        f"/reservations/{second.id}/reviews",
        json={"note": 4},
    ).status_code == 403
    assert client.get(f"/items/{item.id}/reviews").json()[0]["note"] == 5

    client.headers["Authorization"] = f"Bearer {create_access_token(chloe.id)}"
    assert client.post(
        f"/reservations/{second.id}/reviews",
        json={"note": 7},
    ).status_code == 422
    assert client.post(
        f"/reservations/{second.id}/reviews",
        json={"note": 4},
    ).status_code == 201
    item_read = client.get(f"/items/{item.id}")
    assert item_read.status_code == 200
    assert item_read.json()["average_rating"] == 4.5
    assert item_read.json()["review_count"] == 2


def test_review_requires_completed_reservation(client, db, alice, bob) -> None:
    item = Item(
        owner_id=alice.id,
        titre="Perceuse",
        tarif_jour=5,
        disponible=True,
    )
    db.add(item)
    db.flush()
    reservation = Reservation(
        item_id=item.id,
        borrower_id=bob.id,
        date_debut=date(2026, 10, 1),
        date_fin=date(2026, 10, 2),
        statut="active",
    )
    db.add(reservation)
    db.flush()

    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    response = client.post(
        f"/reservations/{reservation.id}/reviews",
        json={"note": 5},
    )

    assert response.status_code == 409
