# Smart E-Commerce Analytics and DailyNest Storefront

A self-directed MySQL and Python analytics project extended into a working **FastAPI + React/TypeScript** shop. The original SQL queries, RFM segmentation, collaborative recommendations, CSV reports and command-line demos remain available. The new storefront is called **DailyNest**.

![DailyNest desktop storefront](docs/screenshots/dailynest-desktop.png)

**Run and check it:** [Line-by-line Windows commands and example shopping journey](docs/CHECK_EVERYTHING.md)

**Project guides:** [55-step build guide](docs/BUILD_FROM_START.md) · [Roadmap status](docs/ROADMAP_STATUS.md) · [Verification results](docs/VERIFICATION.md)

**Project report:** [Self-directed project overview PDF](project_overview.pdf) · [Editable Word report](docs/DailyNest_Project_Report.docx)

Public deployment is deferred. There is no live hosted URL yet.

## What works

- Registration/login, Argon2 password hashes, JWT access, rotating refresh cookies and logout revocation.
- Search, category/price/stock filters, server pagination and sorting; shareable URL filters.
- Persistent cart, backend pricing, atomic inventory changes, safe checkout retries and order history.
- Existing personalized recommendation results plus cold-start popularity/catalog fallback and visible explanations.
- Product views, cart/purchase events, recommendation impressions/clicks and admin CTR reporting.
- Admin product controls and validated order status transitions.
- Migrations, structured request logs, health/readiness endpoints, API/unit/browser tests and Docker/CI configuration.

Checkout is a **cash-on-delivery demonstration**, with no live payment collection or shipping service.

## Architecture

```mermaid
flowchart LR
    R[React + TypeScript] -->|REST /api/v1| F[FastAPI]
    F --> S[Auth + services + SQLAlchemy]
    S --> M[(Existing MySQL database)]
    M --> V[SQL views]
    V --> P[Original Python / Pandas pipeline]
    P --> C[CSV reports]
    P --> O[(Segments + recommendations)]
    O --> F
```

Read [architecture and transaction diagrams](docs/ARCHITECTURE.md) and [API examples](docs/API.md).

## How to run DailyNest

If you have already completed setup, use only these steps. Make sure MySQL is running.

**1. Open PowerShell in the project folder and start the backend:**

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

**2. Open a second PowerShell terminal in the project folder and start the frontend:**

```powershell
cd frontend
npm.cmd run dev -- --port 5173 --strictPort
```

**3. Open [DailyNest](http://127.0.0.1:5173/).** Keep both terminals open. Press `Ctrl+C` in each terminal when you want to stop the site.

If port 5173 is already in use, open the link first: the frontend may already be running. Refresh with `Ctrl+Shift+R`. To restart it, stop the existing frontend with `Ctrl+C` in its terminal before running the command again.

You do not need to reinstall packages, run migrations, seed data, or run tests every time you open the site. First-time setup is below; testing commands are in **Run checks**.

## First-time setup: extend your existing MySQL project

Use Python 3.12, Node.js 22.12+ and MySQL 8.0+. Commands below use PowerShell from the repository root.

```powershell
py -m venv .venv
.venv/Scripts/python.exe -m pip install --upgrade pip
.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
.venv/Scripts/python.exe -m pip install -e .
# Only if .env does not already exist:
Copy-Item .env.example .env
.venv/Scripts/python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

Put that random value in `JWT_SECRET` in `.env`. Set your existing DB_* connection settings. Keep `.env` private. The former local `env` file was moved to ignored `.env` during this extension, so its settings are preserved.

For an empty MySQL server, create a database once through the MySQL client:

```sql
CREATE DATABASE IF NOT EXISTS smart_ecommerce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Then migrate. On an existing project database, back up first; the migrations adopt the original tables and add the web extension without deleting rows.

```powershell
.venv/Scripts/python.exe -m alembic upgrade head
.venv/Scripts/python.exe -m backend.seed
.venv/Scripts/python.exe run_pipeline.py --as-of 2026-09-18
```

Do **not** rerun `sql/setup.sql` on your upgraded database: the old classroom setup resets tables. `backend.seed` loads original sample rows only when the customer table is empty. Existing seeded customers do not automatically receive web passwords.

Install frontend dependencies once:

```powershell
cd frontend
npm.cmd ci
cd ..
```

Setup is complete. Follow **How to run DailyNest** above to start both servers.

Open [storefront](http://127.0.0.1:5173), [Swagger API docs](http://127.0.0.1:8000/docs), [health](http://127.0.0.1:8000/health) or [readiness](http://127.0.0.1:8000/ready). Register a new account to shop. Frontend requests go through the Vite proxy; the browser never connects to MySQL.

### Enable a seeded demo/admin account

```powershell
$env:DEMO_PASSWORD = 'ChooseYourOwnStrongPassword123'
.venv/Scripts/python.exe -m backend.seed --account aarav@example.com --role admin
Remove-Item Env:DEMO_PASSWORD
```

Choose your own password. This explicit local operation enables C101's existing customer record; it does not change customer/order history. It refuses to overwrite an existing account. Sign in using that email/password, then open Profile -> Admin workspace. Public registration always creates a customer role.

### Optional small SQLite web smoke demo

If MySQL is unavailable, set `DATABASE_URL=sqlite:///./tmp/shop.db` in your shell, create `tmp`, then run Alembic and backend.seed. The web application works with a smaller deterministic catalog. **The original analytical SQL and pipeline still require MySQL.** Remove that override before switching back to MySQL.

## Docker setup

Docker Desktop/Compose is required. Fill `.env` with a random JWT_SECRET, nonempty DB_PASSWORD and a different MYSQL_ROOT_PASSWORD. CORS_ORIGINS should include http://localhost:8080.

```powershell
docker compose up --build -d
docker compose exec backend python -m backend.seed
docker compose exec backend python -m ecommerce_analytics --as-of 2026-09-18
```

Open [Docker storefront](http://localhost:8080). MySQL, API and frontend run separately, with a one-shot migration service and health checks. Data persists in the mysql_data volume. `docker compose down` stops services while retaining data. Do not remove the volume unless you intend to delete the demo database.

Docker configuration is included; local Docker execution was unavailable in this environment. The prepared CI workflow builds images when pushed. See [deployment preparation](docs/DEPLOYMENT.md) for HTTPS, hosting and future GitHub work.

## Environment variables

| Variable | Purpose |
|---|---|
| DB_HOST / DB_PORT / DB_NAME | MySQL host, port and database |
| DB_USER / DB_PASSWORD | Server-only database credentials |
| DATABASE_URL | Optional SQLAlchemy override for API/migrations; original CLI uses DB_* |
| JWT_SECRET | Required random signing key, at least 32 characters |
| CORS_ORIGINS | Comma-separated explicit frontend origins |
| COOKIE_SECURE | false only for local HTTP; true behind production HTTPS |
| MYSQL_ROOT_PASSWORD | Docker database initialization; not the API's database account |
| DEMO_PASSWORD | Temporary local variable used only to enable a demo account |
| VITE_API_URL | Frontend API path; defaults to /api/v1; never contains secrets |

## Run checks

```powershell
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -m ruff check backend
.venv/Scripts/python.exe -m black --check backend
.venv/Scripts/python.exe -m mypy backend/app/schemas
.venv/Scripts/python.exe -m pip_audit
cd frontend
npm run lint
npm run typecheck
npm test
npm run build
npm audit
npx playwright install chromium
# Start the backend first against a disposable, seeded MySQL database:
npm run e2e
```

Playwright starts Vite automatically on 127.0.0.1:5173. Include that origin in CORS_ORIGINS. Browser tests create customers/orders and reduce demo stock, so never point them at production. `python -m backend.mysql_check` also writes demonstration records. `python -m backend.profile` makes read-only API measurements and prints an EXPLAIN plan.

A GitHub Actions workflow checks linting, types, tests, MySQL migrations and integration, browser flows, audits, and image builds. Check the repository Actions tab for the latest remote run.

## Original SQL project commands

After original database setup and Python installation, these still work:

```powershell
.\demo.bat
.\questions.bat list
.\questions.bat all
.\questions.bat 14
.venv/Scripts/python.exe run_pipeline.py --as-of 2026-09-18 --no-write
```

The system still answers all 16 business questions about customer spending/frequency, prospects/repeat buyers, inactivity/risk, observed lifetime value, favorite categories, product profit, co-purchases, declining sales, view conversion, recommendations and RFM segments. Read [question commands](docs/QUESTION_COMMANDS.md), [original walkthrough](docs/PROJECT_WALKTHROUGH.md) and [demo guide](docs/DEMO_GUIDE.md).

## Repository map

```text
sql/                         Original schema, seed, views and business questions
src/ecommerce_analytics/      Original Python analytics package
tests/                       Original algorithm tests
backend/app/core/            Settings, database engine, security
backend/app/models/          SQLAlchemy table definitions
backend/app/schemas/          Pydantic contracts
backend/app/repositories/     Catalog, cart-read and recommendation queries
backend/app/services/         Authentication and transactional order rules
backend/app/routes/           Versioned HTTP endpoints and dependencies
backend/migrations/          Alembic revisions
backend/tests/               API and database behavior tests
frontend/src/                React components, pages, client, types and auth
frontend/tests/              Component and Playwright tests
.github/workflows/ci.yml      Prepared continuous integration
reports/                     Generated CSV outputs (ignored)
docs/                        Guides, diagrams, screenshots, evidence
```

## Design decisions and limits

- Existing analytical functions and table names stay compatible. Pending/confirmed orders do not enter the original completed-purchase analysis until shipped/delivered (or paid for legacy orders).
- Backend prices, row locks, transactions and customer-scoped idempotency protect checkout. Product totals shown in the browser are not trusted.
- Refresh cookies are HttpOnly and access tokens remain in memory. Ownership checks run server-side. Passwords use Argon2 and roles cannot be selected at registration.
- Saved recommendation reasons do not expose another customer's code through the public API. CTR measures recorded clicks/impressions, not causal sales attribution.
- Native dialogs, visible focus states, labels and responsive layouts support accessibility. Automated axe checks pass on covered pages; manual assistive-technology review remains a separate task.
- No offline checkout/PWA/IndexedDB/Redis was added without a demonstrated need. Static files are cached safely; private API responses are not.
- Future work: public deployment, password recovery/email verification, real payments/shipping/refunds, production-sized performance testing, data retention and operational alerts. The product illustrations are decorative, not photographs of real inventory.

See [roadmap status](docs/ROADMAP_STATUS.md) for an honest item-by-item accounting. Contributions should follow [CONTRIBUTING.md](CONTRIBUTING.md).
