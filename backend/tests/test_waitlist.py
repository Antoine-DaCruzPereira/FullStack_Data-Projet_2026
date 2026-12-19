from app.core.security import create_access_token


def _create_item(client, owner_id: int) -> dict:
    client.headers["Authorization"] = f"Bearer {create_access_token(owner_id)}"
    response = client.post(
        "/items",
        json={"titre": "Projecteur", "tarif_jour": "9.00"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def _create_reservation(client, borrower_id: int, item_id: int) -> dict:
    client.headers["Authorization"] = f"Bearer {create_access_token(borrower_id)}"
    response = client.post(
        "/reservations",
        json={
            "item_id": item_id,
            "date_debut": "2027-03-10",
            "date_fin": "2027-03-13",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def _join_waitlist(client, user_id: int, item_id: int) -> dict:
    client.headers["Authorization"] = f"Bearer {create_access_token(user_id)}"
    response = client.post(
        "/waitlist",
        json={
            "item_id": item_id,
            "date_debut": "2027-03-10",
            "date_fin": "2027-03-13",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_waitlist_requires_conflict_and_rejects_duplicate(client, alice, bob, chloe) -> None:
    item = _create_item(client, alice.id)
    _create_reservation(client, bob.id, item["id"])

    entry = _join_waitlist(client, chloe.id, item["id"])
    assert entry["available_now"] is False
    assert entry["item"]["titre"] == "Projecteur"

    duplicate = client.post(
        "/waitlist",
        json={
            "item_id": item["id"],
            "date_debut": "2027-03-10",
            "date_fin": "2027-03-13",
        },
    )
    assert duplicate.status_code == 409

    free_slot = client.post(
        "/waitlist",
        json={
            "item_id": item["id"],
            "date_debut": "2027-04-10",
            "date_fin": "2027-04-13",
        },
    )
    assert free_slot.status_code == 409

    owner_attempt = client.post(
        "/waitlist",
        json={
            "item_id": item["id"],
            "date_debut": "2027-03-10",
            "date_fin": "2027-03-13",
        },
        headers={"Authorization": f"Bearer {create_access_token(alice.id)}"},
    )
    assert owner_attempt.status_code == 403


def test_waitlist_shows_slot_when_reservation_is_cancelled(client, alice, bob, chloe) -> None:
    item = _create_item(client, alice.id)
    reservation = _create_reservation(client, bob.id, item["id"])
    _join_waitlist(client, chloe.id, item["id"])

    client.headers["Authorization"] = f"Bearer {create_access_token(alice.id)}"
    cancelled = client.patch(
        f"/reservations/{reservation['id']}",
        json={"statut": "annulee"},
    )
    assert cancelled.status_code == 200

    client.headers["Authorization"] = f"Bearer {create_access_token(chloe.id)}"
    entries = client.get("/waitlist/me")
    assert entries.status_code == 200
    assert len(entries.json()) == 1
    assert entries.json()[0]["available_now"] is True

    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    rebooked = client.post(
        "/reservations",
        json={
            "item_id": item["id"],
            "date_debut": "2027-03-10",
            "date_fin": "2027-03-13",
        },
    )
    assert rebooked.status_code == 201

    client.headers["Authorization"] = f"Bearer {create_access_token(chloe.id)}"
    entries = client.get("/waitlist/me")
    assert entries.json()[0]["available_now"] is False

    client.headers["Authorization"] = f"Bearer {create_access_token(alice.id)}"
    released_again = client.patch(
        f"/reservations/{rebooked.json()['id']}",
        json={"statut": "annulee"},
    )
    assert released_again.status_code == 200

    client.headers["Authorization"] = f"Bearer {create_access_token(chloe.id)}"
    booked = client.post(
        "/reservations",
        json={
            "item_id": item["id"],
            "date_debut": "2027-03-10",
            "date_fin": "2027-03-13",
        },
    )
    assert booked.status_code == 201
    assert client.get("/waitlist/me").json() == []


def test_waitlist_entries_are_private_and_can_only_be_cancelled_by_owner(
    client,
    alice,
    bob,
    chloe,
) -> None:
    item = _create_item(client, alice.id)
    _create_reservation(client, bob.id, item["id"])
    entry = _join_waitlist(client, chloe.id, item["id"])

    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"
    assert client.get("/waitlist/me").json() == []
    assert client.delete(f"/waitlist/{entry['id']}").status_code == 403

    client.headers["Authorization"] = f"Bearer {create_access_token(chloe.id)}"
    assert client.delete(f"/waitlist/{entry['id']}").status_code == 204
    assert client.get("/waitlist/me").json() == []
