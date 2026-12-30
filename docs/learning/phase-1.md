# Phase 1: Catalog and inventory

Phase 1 turns the empty building into a shop you can walk through. There are 40 made-up styles in 616 sizes and colors, each with its own stock count. Customers can search, filter and see what is in stock. Buying comes in Phase 2.

## The path of one search

You choose Kids, Blue and size 6, then press **Show results**.

1. The **browser** asks the website for `/products?audience=kids&color=Blue&size=6`.
2. The **website** (Next.js) passes those choices to the API.
3. The **API** (FastAPI) checks that the choices make sense and writes a database question.
4. The **database** (Postgres) finds the matching items and subtracts reserved stock from stock on hand.
5. The answer travels back the same way, and the website draws the cards.

The browser never talks to the database. That is how the API can apply the business rules every time.

## What we built

### Six database tables

- **What it is:** `categories`, `products`, `product_images`, `variants`, `inventory` and `inventory_movements`. They are described in `backend/app/models.py`.
- **Why:** "Pullover Hoodie" is one product, but a customer buys "Pullover Hoodie, blue, size 6". That exact choice is a **variant**, and stock is counted per variant (BR-INV-1).
- **In the store:** the hoodie is stored once, with 16 variants under it.
- **Remember:** product = the style, variant = what goes in the box.

### Migrations (Alembic)

- **What it is:** numbered files in `backend/migrations/versions` that build or change the tables step by step.
- **Why:** your laptop, the automatic checks and the live store must all have the same tables.
- **In the store:** Render runs `alembic upgrade head` each time the API starts. It applies only the steps that are missing.
- **Remember:** a migration is to the database what a commit is to the code.

### Stock that can be trusted

- **What it is:** stock changes only through `record_movement` in `backend/app/inventory.py`. It changes the number and writes a history line together (BR-INV-2).
- **Why:** if the count looks wrong one day, the history shows how it got there.
- **In the store:** the database refuses to edit or delete history, and refuses stock below zero (BR-INV-5).
- **Remember:** available = on hand minus reserved (BR-INV-3). Customers see only "available".

### The API's new addresses

| Address | What it answers |
| --- | --- |
| `/products` | Search results, with filters, sorting and pages |
| `/products/{id}` | One product with the stock of every size and color |
| `/filters` | The choices in the filter panel |
| `/health` | Now also says whether the database is connected |

- **Why:** the website and the later staff dashboard can both use the same addresses.
- **Remember:** while the API runs on your laptop, http://localhost:8000/docs lets you try each one.

### Search

- **What it is:** Postgres full-text search. It understands word endings, so "shirts" finds "shirt".
- **Why:** it comes with the database, so there is nothing extra to run or pay for.
- **In the store:** it looks at the name, brand, fabric, category, age group and colors.
- **Remember:** filters must all match the same variant. "Blue, size 6" never shows a hoodie that has blue only in size 8.

### The shop pages

- **What it is:** a home page, a results page and a product page in `frontend/src/app`.
- **Why:** every choice goes into the page address, so you can bookmark or share a search.
- **In the store:** a size shows "17 in stock", "Only 3 left" or "Out of stock" (BR-INV-4).
- **Remember:** stock is asked for on every visit and never saved, so refreshing shows the true number.

### A database on your laptop (Docker)

- **What it is:** `docker-compose.yml` starts a private Postgres database inside Docker.
- **Why:** you can try anything without touching the live store.
- **In the store:** the laptop uses Docker and the live site uses Supabase. Only the `DATABASE_URL` setting is different.
- **Remember:** the Supabase password goes only in Render's private settings.

### Closed doors in Supabase

- **What it is:** row-level security is on for every table, with no exceptions listed.
- **Why:** Supabase can offer tables straight to browsers. This closes that door.
- **In the store:** only our API can read or change these tables, and a test fails if a new table is left open.
- **Remember:** closed first, then open only what is needed.

### Tests that use a real database

- **What it is:** 39 tests. They build a separate test database, run the migrations and undo their changes afterwards.
- **Why:** rules such as "never below zero" live in the database, so only a real one can prove them.
- **In the store:** a test named `test_br_inv_5_...` proves rule BR-INV-5.
- **Remember:** if a business rule changes, its test changes in the same pull request.

## Words to know

| Word | Meaning |
| --- | --- |
| SKU | The unique code of one variant, such as `K05-BLUE-6` |
| Seed data | Starting data that a script adds, so the shop is not empty |
| Query | A question to the database |
| Transaction | Several changes that are all saved, or none are |
| Foreign key | A column that points to a row in another table |

## Commands used

| Command | What it does |
| --- | --- |
| `docker compose up -d` | Starts the laptop database |
| `docker compose stop` | Stops it and keeps its data |
| `uv run alembic upgrade head` | Brings the tables up to date |
| `uv run python -m app.seed` | Adds the demo catalog to an empty database |
| `uv run python -m app.receive_stock K05-BLUE-6 10` | Records 10 more blue hoodies in size 6 |
| `uv run pytest` | Runs the backend tests |

## Try it yourself

1. Open the Pullover Hoodie in blue and note the stock of size 6.
2. Run the `receive_stock` command above.
3. Refresh the page. The number is 10 higher.

You have just watched the warehouse update the website.
