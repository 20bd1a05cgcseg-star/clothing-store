"""Alembic runs this file to connect to the database and apply the migrations."""

from alembic import context
from sqlalchemy import create_engine

from app.config import settings
from app.models import Base

# The tests pass their own database address. Everyone else uses the normal setting.
database_url = context.config.attributes.get("database_url", settings.sqlalchemy_url)

engine = create_engine(database_url, connect_args={"connect_timeout": 10})
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
