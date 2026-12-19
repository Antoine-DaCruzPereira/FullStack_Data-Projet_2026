from datetime import date

from fastapi.testclient import TestClient

from app.api_client import ApiError, api_client
from app.auth import COOKIE_NAME
from app.main import app


def _item_detail_data() -> dict:
    return {
        "id": 8,
        "owner_id": 1,
        "titre": "Tente",
        "description": "Une tente",
        "tarif_jour": "5.00",
        "disponible": True,
        "owner": {"display_name": "Alice"},
        "tags": [],
        "average_rating": None,
        "review_count": 0,
    }


def test_reservation_conflict_offers_waitlist_for_same_dates(monkeypatch) -> None:
    def conflict(**kwargs) -> None:
        raise ApiError(409, "Ce créneau est déjà réservé.")

    monkeypatch.setattr(api_client, "create_reservation", conflict)
    monkeypatch.setattr(api_client, "get_item", lambda item_id: _item_detail_data())
    monkeypatch.setattr(api_client, "list_reviews", lambda item_id: [])
    monkeypatch.setattr(api_client, "list_reservations", lambda **kwargs: [])
    monkeypatch.setattr(
        api_client,
        "me",
        lambda **kwargs: {"id": 2, "display_name": "Bob"},
    )
    with TestClient(app) as client:
        client.cookies.set(COOKIE_NAME, "valid-token")
        response = client.post(
            "/items/8/reservations",
            data={"date_debut": "2027-07-01", "date_fin": "2027-07-05"},
        )

    assert response.status_code == 409
    assert 'action="/items/8/waitlist"' in response.text
    assert 'name="date_debut" value="2027-07-01"' in response.text
    assert 'name="date_fin" value="2027-07-05"' in response.text


def test_join_waitlist_redirects_to_profile(monkeypatch) -> None:
    def create_entry(
        *,
        token: str | None,
        item_id: int,
        date_debut: date,
        date_fin: date,
    ) -> dict:
        assert token == "valid-token"
        assert item_id == 8
        assert date_debut == date(2027, 7, 1)
        assert date_fin == date(2027, 7, 5)
        return {}

    monkeypatch.setattr(api_client, "create_waitlist_entry", create_entry)
    with TestClient(app) as client:
        client.cookies.set(COOKIE_NAME, "valid-token")
        response = client.post(
            "/items/8/waitlist",
            data={"date_debut": "2027-07-01", "date_fin": "2027-07-05"},
            follow_redirects=False,
        )

    assert response.status_code == 303
    assert response.headers["location"].startswith("/profil?message=")
