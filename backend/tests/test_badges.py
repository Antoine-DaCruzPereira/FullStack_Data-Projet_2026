from app.core.security import create_access_token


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

    assert all(badge["earned"] for badge in alice_badges.values()), alice_badges
    assert all(badge["earned_at"] is not None for badge in alice_badges.values())
    assert alice_badges["regular_lender"]["progress"] == 3
    assert alice_badges["regular_borrower"]["progress"] == 3
    assert alice_badges["versatile_member"]["progress"] == 1
    assert bob_badges["first_contribution"]["earned"] is True
    assert bob_badges["regular_borrower"]["earned"] is True
    assert bob_badges["regular_lender"]["earned"] is False
    assert bob_badges["versatile_member"]["earned"] is False
    assert len(alice_badges) == 4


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
