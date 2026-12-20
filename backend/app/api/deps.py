from collections.abc import Generator
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessConflict
from app.core.security import decode_access_token
from app.db.session import SessionLocal
from app.models.user import User
from app.repositories.badge import BadgeRepository
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.review import ReviewRepository
from app.repositories.tag import TagRepository
from app.repositories.user import UserRepository
from app.repositories.waitlist import WaitlistRepository
from app.services.auth import AuthService
from app.services.badge import BadgeService
from app.services.item import ItemService
from app.services.reservation import ReservationService
from app.services.review import ReviewService
from app.services.waitlist import WaitlistService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def credentials_exception() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Identifiants invalides.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise BusinessConflict("Conflit avec les données existantes.") from exc
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(token: Annotated[str | None, Depends(oauth2_scheme)], db: DbSession) -> User:
    if token is None:
        raise credentials_exception()
    try:
        user_id = decode_access_token(token)
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        raise credentials_exception() from None
    user = UserRepository(db).get(user_id)
    if user is None:
        raise credentials_exception()
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def get_optional_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    db: DbSession,
) -> User | None:
    if token is None:
        return None
    try:
        user_id = decode_access_token(token)
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        return None
    return UserRepository(db).get(user_id)


OptionalCurrentUser = Annotated[User | None, Depends(get_optional_current_user)]


def get_auth_service(db: DbSession) -> AuthService:
    return AuthService(UserRepository(db))


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


def get_item_service(db: DbSession) -> ItemService:
    return ItemService(ItemRepository(db), TagRepository(db))


ItemServiceDep = Annotated[ItemService, Depends(get_item_service)]


def get_reservation_service(db: DbSession) -> ReservationService:
    return ReservationService(
        ReservationRepository(db),
        ItemRepository(db),
        WaitlistRepository(db),
        BadgeService(BadgeRepository(db)),
    )


ReservationServiceDep = Annotated[ReservationService, Depends(get_reservation_service)]


def get_review_service(db: DbSession) -> ReviewService:
    return ReviewService(
        ReviewRepository(db),
        ReservationRepository(db),
        ItemRepository(db),
        BadgeService(BadgeRepository(db)),
    )


ReviewServiceDep = Annotated[ReviewService, Depends(get_review_service)]


def get_waitlist_service(db: DbSession) -> WaitlistService:
    return WaitlistService(
        WaitlistRepository(db),
        ItemRepository(db),
        ReservationRepository(db),
    )


WaitlistServiceDep = Annotated[WaitlistService, Depends(get_waitlist_service)]


def get_badge_service(db: DbSession) -> BadgeService:
    return BadgeService(BadgeRepository(db))


BadgeServiceDep = Annotated[BadgeService, Depends(get_badge_service)]
