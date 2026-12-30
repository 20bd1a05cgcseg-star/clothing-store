#!/usr/bin/env bash
# Render runs this to start the API. It stops at the first step that fails.
set -euo pipefail

uv run --no-dev alembic upgrade head   # bring the database tables up to date
uv run --no-dev python -m app.seed     # add the demo catalog if the database is empty
exec uv run --no-dev uvicorn app.main:app --host 0.0.0.0 --port "$PORT"
