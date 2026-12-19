from fastapi.testclient import TestClient

from app.api_client import api_client
from app.auth import COOKIE_NAME
from app.main import app


def test_profile_redirects_anonymous_user_to_login() -> None:
    with TestClient(app) as client:
        response = client.get("/profil", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/connexion?suivant=%2Fprofil"


def test_profile_shows_member_dashboard(monkeypatch) -> None:
    def member_for_token(*, token: str) -> dict[str, str]:
        assert token == "valid-token"
        return {
            "display_name": "Alice",
            "email": "alice@example.com",
        }

    def empty_waitlist(*, token: str) -> list:
        assert token == "valid-token"
        return []

    def member_items(*, token: str) -> list[dict]:
        assert token == "valid-token"
        return [
            {
                "id": 8,
                "titre": "Perceuse",
                "tarif_jour": "5.00",
                "disponible": True,
            }
        ]

    def unearned_badges(*, token: str) -> list[dict]:
        assert token == "valid-token"
        return [
            {
                "name": "Première contribution",
                "description": "Terminer un prêt ou un emprunt.",
                "progress": 0,
                "target": 1,
                "earned": False,
                "earned_at": None,
            }
        ]

    monkeypatch.setattr(
        api_client,
        "me",
        member_for_token,
    )
    monkeypatch.setattr(api_client, "list_my_items", member_items)
    monkeypatch.setattr(api_client, "list_waitlist", empty_waitlist)
    monkeypatch.setattr(api_client, "list_badges", unearned_badges)
    with TestClient(app) as client:
        client.cookies.set(COOKIE_NAME, "valid-token")
        response = client.get("/profil")

    assert response.status_code == 200
    assert "Alice" in response.text
    assert "Mes objets partagés" in response.text
    assert "Perceuse" in response.text
    assert "Ma liste d'attente" in response.text
    assert "Mes badges" in response.text
