import os
from collections.abc import Generator

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("JWT_SECRET", "test-only-secret-key-that-is-at-least-32-bytes")
os.environ.setdefault("JWT_EXPIRE_MINUTES", "60")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.main import app
from app.models import Base, User

test_engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


@event.listens_for(test_engine, "connect")
def enable_sqlite_foreign_keys(connection, _record) -> None:
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
    connection.create_function(
        "lower",
        1,
        lambda value: value.lower() if value is not None else None,
    )


TestSession = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)


@pytest.fixture
def db() -> Generator[Session, None, None]:
    Base.metadata.create_all(test_engine)
    session = TestSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(test_engine)


@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def alice(db: Session) -> User:
    user = User(
        email="alice@example.com",
        password_hash="fixture-hash",
        display_name="Alice",
    )
    db.add(user)
    db.flush()
    db.commit()
    return user


@pytest.fixture
def bob(db: Session) -> User:
    user = User(
        email="bob@example.com",
        password_hash="fixture-hash",
        display_name="Bob",
    )
    db.add(user)
    db.flush()
    db.commit()
    return user


@pytest.fixture
def chloe(db: Session) -> User:
    user = User(
        email="chloe@example.com",
        password_hash="fixture-hash",
        display_name="Chloé",
    )
    db.add(user)
    db.flush()
    db.commit()
    return user


def authorize(client: TestClient, user_id: int) -> None:
    from app.core.security import create_access_token

    client.headers["Authorization"] = f"Bearer {create_access_token(user_id)}"
