from app.core.security import hash_password, verify_password


def test_password_hash_is_salted_and_verifiable() -> None:
    first = hash_password("a-long-password")
    second = hash_password("a-long-password")

    assert first != second
    assert verify_password("a-long-password", first)
    assert not verify_password("wrong-password", first)


def test_malformed_password_hash_is_rejected() -> None:
    assert not verify_password("password", "x")
    assert not verify_password("password", "pbkdf2_sha256$0$$")
