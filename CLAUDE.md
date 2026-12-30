# Rules for AI agents

Demo online clothing store: US only, one Chicago warehouse. The owner is learning, so prefer clear code over clever code.

- Business rules (wins on conflicts): https://claude.ai/artifact/3VFcSMKCXcSAr5oUQGt2sS
- Architecture: https://claude.ai/artifact/FqyRzynrHAjfc4UciNRJUp

## Layout

- `backend/`: FastAPI, Python 3.13, uv. The only code that writes to the database.
- `backend/migrations/`: database changes. Never edit a migration that is already on `main`; add a new one, and turn on row-level security for every new table.
- `frontend/`: Next.js, TypeScript, Tailwind. Read `frontend/AGENTS.md` before writing Next.js code.
- `docs/learning/`: one learning note per phase.

## Checks to run before every commit

The backend tests need the local database: `docker compose up -d`.

    cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy app tests && uv run pytest
    cd frontend && npm run lint && npm run typecheck && npm run build

## Git

- Never push to `main`, force push, or merge a pull request. The owner reviews and merges.
- One feature or fix per branch and pull request. Fill in the pull request template.
- Commit messages start with `feat:`, `fix:`, `docs:`, `test:` or `chore:`.
- Never skip, disable or weaken a test or check to make it pass.

## This repository is public

- Never commit keys, passwords, tokens, real customer data or personal email addresses.
- Real settings live in git-ignored `.env` files and in GitHub, Vercel and Render private settings. When you add a setting, add its name with a blank or local value to `.env.example`.
- Never put a secret in a `NEXT_PUBLIC_` variable. Visitors can read those.
- Seed data and tests use made-up people only. Logs use ids, not names, emails or addresses.
- If a key is ever committed, stop and tell the owner to revoke it. Deleting it from Git is not enough.

## Code

- A change to a business rule needs a test that names its BR- number.
- Stock changes only through `record_movement` in `backend/app/inventory.py`.
- Money is stored as whole cents, never as decimals.
- Name any new dependency, and why it is needed, in the pull request.
- Each phase ends with `docs/learning/phase-N.md`: what we did, why, its purpose, key points and commands.
