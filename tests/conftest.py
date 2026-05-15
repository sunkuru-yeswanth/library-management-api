"""
Test Configuration (conftest.py)
================================
Sets up an **in-memory SQLite** database and overrides FastAPI's ``get_db``
dependency so that every test runs against a fresh, isolated database.

No PostgreSQL required to run the tests!

How it works:
    1. We patch ``app.database.engine`` with a SQLite in-memory engine BEFORE
       any routes or models try to use it.
    2. Each test gets a fresh set of tables (created/dropped via fixtures).
    3. The ``client`` fixture provides a FastAPI TestClient wired to the
       test database.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# ── In-memory SQLite engine for testing ───────────────────────────────────────
SQLALCHEMY_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Patch the app's database module BEFORE importing anything that uses it
import app.database as _db_module  # noqa: E402

_db_module.engine = test_engine
_db_module.SessionLocal = TestingSessionLocal

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def setup_database():
    """Create all tables before each test and drop them after."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def db_session():
    """Provide a clean database session for direct CRUD testing."""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    """
    Provide a FastAPI TestClient that uses the test database session.
    Overrides the ``get_db`` dependency for the duration of the test.
    """

    def _override_get_db():
        try:
            yield db_session
        finally:
            pass  # session is closed by the db_session fixture

    app.dependency_overrides[get_db] = _override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
