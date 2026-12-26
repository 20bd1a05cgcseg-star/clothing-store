# Phase 0: Foundations

Phase 0 builds no store features. It builds the safe workspace that every later feature goes through.

## The path of one change

1. The agent creates a **branch**, a separate copy of the code where work can't break anything.
2. It **commits** (saves a labelled step) and **pushes** (uploads the branch to GitHub).
3. It opens a **pull request**, a page that shows exactly what would change.
4. GitHub runs the automatic checks.
5. You read the change and **merge** it into `main`, the official version.

## What we set up

### Two starter apps

- **What it is:** `backend/` is a FastAPI app with one address, `/health`. `frontend/` is a Next.js page that calls it.
- **Why:** it proves the two halves can talk before we add anything complicated.
- **In the store:** the website will ask the API for products, stock and orders in the same way.
- **Remember:** the website never talks to the database to change data. It asks the API.

### Automatic checks (CI)

- **What it is:** `.github/workflows/ci.yml` tells GitHub what to run on every pull request.
- **Why:** a computer checks every change the same way, whoever wrote it.
- **In the store:** a change that breaks the 6 business day rule will fail its test before it reaches customers.
- **Remember:** a red check means "not ready". Fix the cause, never remove the check.

| Check | What it does |
| --- | --- |
| `backend` | Ruff looks for mistakes and style, mypy checks types, pytest runs the tests |
| `frontend` | ESLint looks for mistakes, TypeScript checks types, then the site is built |
| `secrets` | Gitleaks looks for keys and passwords in the commits |
| `codeql` | GitHub looks for security holes in the code |

### Protected main branch

- **What it is:** a GitHub rule, saved in `docs/setup/main-ruleset.json`.
- **Why:** nobody, including the agent and you, can push straight to `main`.
- **In the store:** `main` is what will be deployed, so only checked changes reach the live site.
- **Remember:** your click on Merge is the approval.

### Secrets kept out of GitHub

- **What it is:** real keys go in `.env` files, which `.gitignore` tells Git to skip. `.env.example` lists the setting names without real values.
- **Why:** this repository is public, so anyone can read it, including its history.
- **In the store:** the Supabase and Stripe secret keys will live in `.env` on the laptop and in private settings on GitHub, Vercel and Render.
- **Remember:** if a key is ever uploaded, cancel it and make a new one. Deleting the file is not enough.

### Rules for the AI agent

- **What it is:** `CLAUDE.md` holds the instructions, and `.claude/settings.json` blocks some commands when Claude Code runs on the laptop.
- **Why:** instructions can be missed, so the important ones are also enforced by GitHub.
- **In the store:** every feature from Phase 1 on is built under these rules.
- **Remember:** trust the checks around the agent, not only the agent.

## Commands used

| Command | What it does |
| --- | --- |
| `git clone <address>` | Downloads the repository |
| `git switch -c my-branch` | Creates a branch |
| `git commit -m "feat: ..."` | Saves a step with a message |
| `git push` | Uploads the branch |
| `uv sync` | Installs the backend's packages |
| `uv run pytest` | Runs the backend tests |
| `npm install` | Installs the frontend's packages |
| `npm run dev` | Starts the website on the laptop |
