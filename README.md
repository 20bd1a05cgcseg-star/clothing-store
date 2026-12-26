# Clothing Store

A demo online clothing store, built to learn how a real product team works. It ships only within the US, from one warehouse in Chicago. All products, customers and orders are made up, and payments use Stripe test mode.

Live website: https://clothing-store-psi-ten.vercel.app. It says "API not connected" until the API is hosted.

| Part | Built with |
| --- | --- |
| `frontend/` | Next.js, TypeScript, Tailwind |
| `backend/` | Python, FastAPI |
| Database and login (from Phase 1) | Supabase |

## Run it on your laptop

You need uv and Node.js 24 or newer. Start the API:

```bash
cd backend
cp .env.example .env
uv sync
uv run uvicorn app.main:app --reload
```

In a second terminal, start the website:

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Open http://localhost:3000. It should say "API connected (local)". The API's own documentation page is http://localhost:8000/docs.

## How changes are made

Every change goes through a pull request. Automatic checks must pass and the owner merges it. [CLAUDE.md](CLAUDE.md) has the rules AI agents follow, and [docs/learning](docs/learning) explains each phase.
