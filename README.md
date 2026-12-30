# Clothing Store

A demo online clothing store, built to learn how a real product team works. It ships only within the US, from one warehouse in Chicago. All products, customers and orders are made up, and payments use Stripe test mode.

Live website: https://clothing-store-psi-ten.vercel.app.

| Part | Built with |
| --- | --- |
| `frontend/` | Next.js, TypeScript, Tailwind |
| `backend/` | Python, FastAPI, SQLAlchemy |
| Database | Postgres: Docker on a laptop, Supabase for the live store |

## Run it on your laptop

You need uv, Docker and Node.js 24 or newer. Start the database and the API:

```bash
docker compose up -d
cd backend
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run python -m app.seed
uv run uvicorn app.main:app --reload
```

In a second terminal, start the website:

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Open http://localhost:3000. The bottom of the page should say "API connected (local), database connected". The API's own documentation page is http://localhost:8000/docs.

## How the live API starts

Render runs `bash start.sh` in `backend/`. It updates the tables, adds the demo catalog if the database is empty, then starts the API. It needs `DATABASE_URL` (Supabase's session pooler address) in Render's private settings.

## How changes are made

Every change goes through a pull request. Automatic checks must pass and the owner merges it. [CLAUDE.md](CLAUDE.md) has the rules AI agents follow, and [docs/learning](docs/learning) explains each phase.
