from app.core.exceptions import EmailAlreadyUsed
from app.core.security import hash_password, verify_password
from app.models.user import User
from app.repositories.user import UserRepository


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def register(self, *, email: str, password: str, display_name: str) -> User:
        normalized_email = email.lower()
        if self.users.get_by_email(normalized_email) is not None:
            raise EmailAlreadyUsed("Un compte existe déjà avec cet email.")
        return self.users.add(
            User(
                email=normalized_email,
                password_hash=hash_password(password),
                display_name=display_name,
            )
        )

    def authenticate(self, *, email: str, password: str) -> User | None:
        user = self.users.get_by_email(email.lower())
        if user is None or not verify_password(password, user.password_hash):
            return None
        return user
