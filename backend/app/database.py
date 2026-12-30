from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings

# The engine keeps a few connections open and shares them between requests.
# It connects on first use, so the API can start even when the database is down.
engine = create_engine(
    settings.sqlalchemy_url,
    pool_size=5,
    max_overflow=0,
    pool_pre_ping=True,  # replace connections that the database has closed
    connect_args={"connect_timeout": 5},
)

SessionLocal = sessionmaker(engine)


def get_session() -> Iterator[Session]:
    """Give one request its own database session, and close it afterwards."""
    with SessionLocal() as session:
        yield session
