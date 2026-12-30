"""Shared test setup. Tests use their own database, so they never touch your local catalog."""

from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, make_url, text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_session
from app.main import app
from app.seed import seed

NORMAL_URL = make_url(settings.sqlalchemy_url)
TEST_URL = NORMAL_URL.set(database="clothing_store_test")


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    """Make an empty test database, run the real migrations on it and add the demo catalog."""
    if NORMAL_URL.host not in ("localhost", "127.0.0.1"):
        pytest.exit("Tests run only on a local database. Check DATABASE_URL in backend/.env.")

    server = create_engine(NORMAL_URL, isolation_level="AUTOCOMMIT")
    with server.connect() as connection:
        connection.execute(text("DROP DATABASE IF EXISTS clothing_store_test WITH (FORCE)"))
        connection.execute(text("CREATE DATABASE clothing_store_test"))
    server.dispose()

    config = Config("alembic.ini")
    config.attributes["database_url"] = TEST_URL
    command.upgrade(config, "head")

    test_engine = create_engine(TEST_URL)
    with Session(test_engine) as session:
        seed(session)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    """A database session whose changes are undone after the test, even committed ones."""
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as test_session:
            yield test_session
        transaction.rollback()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    """The API, using the test's own database session."""
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()
