def test_register_hashes_password_and_login_returns_token(client) -> None:
    registered = client.post(
        "/auth/register",
        json={
            "email": "new@example.com",
            "password": "a-strong-password",
            "display_name": "New User",
        },
    )

    assert registered.status_code == 201
    assert "password_hash" not in registered.json()
    assert "password" not in registered.json()

    login = client.post(
        "/auth/login",
        data={"username": "new@example.com", "password": "a-strong-password"},
    )

    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"
    assert login.json()["expires_in"] == 3600

    client.headers["Authorization"] = f"Bearer {login.json()['access_token']}"
    me = client.get("/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == "new@example.com"


def test_registration_validation_and_duplicate_email(client) -> None:
    payload = {
        "email": "alice@example.com",
        "password": "a-strong-password",
        "display_name": "Alice",
    }

    assert client.post("/auth/register", json=payload).status_code == 201
    assert client.post("/auth/register", json=payload).status_code == 409
    assert client.post(
        "/auth/register",
        json={**payload, "email": "not-an-email"},
    ).status_code == 422
    assert client.post(
        "/auth/register",
        json={**payload, "email": "other@example.com", "password": "short"},
    ).status_code == 422


def test_login_uses_same_error_for_unknown_email_and_wrong_password(client) -> None:
    wrong_password = client.post(
        "/auth/login",
        data={"username": "missing@example.com", "password": "wrong-password"},
    )
    unknown_email = client.post(
        "/auth/login",
        data={"username": "unknown@example.com", "password": "wrong-password"},
    )

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()
    assert wrong_password.headers["www-authenticate"] == "Bearer"


def test_protected_route_returns_consistent_401(client) -> None:
    missing = client.get("/auth/me")
    client.headers["Authorization"] = "Bearer malformed"
    malformed = client.get("/auth/me")

    assert missing.status_code == malformed.status_code == 401
    assert missing.json() == malformed.json()
    assert missing.headers["www-authenticate"] == "Bearer"
