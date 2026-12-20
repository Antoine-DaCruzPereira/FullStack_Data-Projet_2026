from fastapi.testclient import TestClient

from app.api_client import api_client
from app.auth import COOKIE_NAME
from app.main import app


def test_my_reservations_displays_only_borrower_bookings(monkeypatch) -> None:
    def own_bookings(*, token: str | None, skip: int = 0, limit: int = 20) -> list:
        assert token == "valid-token"
        return [
            {
                "id": 12,
                "item": {"id": 8, "titre": "Vélo"},
                "date_debut": "2026-12-21",
                "date_fin": "2026-12-25",
                "statut": "active",
                "borrower_id": 2,
            }
        ]

    def unexpected_related_reservations(**kwargs) -> list:
        raise AssertionError("The related-reservations endpoint must not be used.")

    monkeypatch.setattr(api_client, "list_my_reservations", own_bookings)
    monkeypatch.setattr(
        api_client,
        "list_reservations",
        unexpected_related_reservations,
    )

    with TestClient(app) as client:
        client.cookies.set(COOKIE_NAME, "valid-token")
        response = client.get("/mes-reservations")

    assert response.status_code == 200
    assert "Vélo" in response.text
    assert "Réservé par vous" in response.text
