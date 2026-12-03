# The whole project, from the first SQL file to the web application

This guide covers the earlier SQL/Python project and the new web extension. Follow the numbered steps to understand what file to create first, what belongs in it, why it exists, and how it connects to the next file.

The original SQL and Python files existed before the web extension. Their order below is reconstructed from dependencies rather than a claim about every historical edit. The project scope and enhancement roadmap guide the extension. Public deployment remains deferred.

## 1. Define the project scope

**Files:** `docs/Smart_Ecommerce_Project_Problem_Statement.md`, `ecommerce_project_enhancement_roadmap.md`.

The central question is: what does each customer buy, how valuable are they, what might they buy next, and which customers or products need attention? List the required inputs (customers, products, orders, payments) and outputs (SQL reports, RFM segments, recommendations, CSVs). Keep the PDF as the original specification and the Markdown statement as a searchable companion. Do not start with screens before understanding the data.

## 2. Create the schema first

**First implementation file:** `sql/01_schema.sql`.

Create customers and categories, then products, orders, order_items and payments. Add reviews, product_views, customer_segments and recommendations. This ordering follows dependencies: a product needs an existing category; an order item needs an existing order and product.

The key relationship is Customer -> Order -> Order Item -> Product -> Category. An order can contain many products and a product can appear in many orders. order_items resolves that many-to-many relationship and stores the historical sale price.

Use DECIMAL for money, primary keys for identity, foreign keys for valid relationships, UNIQUE for codes/email, NOT NULL for required facts and CHECK constraints for valid amounts and quantities. The original schema script resets its demo tables. After adding the web application, use migrations instead; rerunning the old reset would erase business data.

## 3. Insert meaningful sample data

**File:** `sql/02_seed_data.sql`.

Insert categories before products, customers before orders and order lines after both orders and products exist. The original seed has customer codes starting at C101, 16 products across six categories, varied dates/frequencies and a cancelled order. These examples make inactivity, repeat purchases, product pairs and monthly comparisons testable.

Prices are Indian rupees. Fixed dates make demonstrations reproducible. Small data with known answers is more useful during development than a large random dataset.

## 4. Create reusable views

**File:** `sql/03_views.sql`.

Start with v_order_totals: quantity times historical price, minus item/order discounts, plus shipping. Keep paid, shipped and delivered orders. Build customer metrics and product performance from this definition. LEFT JOIN keeps customers and products without purchases visible.

A view is a named query. It prevents different reports from calculating revenue in conflicting ways and gives Python a stable input contract.

## 5. Answer the business questions

**File:** `sql/04_business_analysis.sql`.

GROUP BY creates one result per customer/product. HAVING filters aggregate results. CASE labels prospects, one-time buyers and repeat customers. Window functions rank each customer's favorite categories. CTEs make multi-step monthly comparisons readable.

For products bought together, self-join order_items on order_id and require the first product ID to be smaller than the second; this removes self-pairs and reversed duplicates. For falling sales, compare the latest month present in the data with the preceding month. The question launcher exposes 16 business questions; one SQL section can answer more than one question.

## 6. Demonstrate a transaction

**File:** `sql/05_transaction_example.sql`.

An order affects its header, lines, payment and stock. A transaction makes those updates succeed or fail together. Otherwise a crash could reduce stock without saving the order. The original example teaches the SQL concept; the later API checkout service adds ownership, locking and retry protection around it.

## 7. Add the original setup entry point

**File:** `sql/setup.sql`.

Call schema, seed and views in order. From the project root, use the MySQL client's `SOURCE sql/setup.sql;` for a disposable original demo. It is not the upgrade command for the extended application.

## 8. Draw the relationships

**Files:** `docs/erp.png`, ER diagram in `docs/PROJECT_WALKTHROUGH.md`.

Show customers placing orders, orders containing items, and products belonging to categories. Payments belong to orders; reviews and views link customers to products. Explain primary keys as identities and foreign keys as references. The diagram helps people understand the schema but does not replace database-enforced constraints.

## 9. Define the Python package

**Files:** `pyproject.toml`, `requirements.txt`, `src/ecommerce_analytics/__init__.py`.

Pandas handles tabular data, NumPy handles numerical operations, SQLAlchemy manages connections and queries, PyMySQL supplies the MySQL driver, and python-dotenv reads local settings. The src layout and `pip install -e .` make imports reliable. The package exposes an ecommerce-pipeline command.

The extension adds backend-specific dependencies separately. pytest was upgraded to a patched version range during the dependency audit.

## 10. Separate secrets from source

**Files:** `.env.example`, `.gitignore`, local `.env`.

Commit variable names and safe examples, not real passwords. The existing tracked `env` file was moved to ignored `.env`, preserving the local DB settings. A random JWT key was added locally. `.env` is not a deliverable to publish. If real credentials previously entered remote Git history, deleting the current file does not remove them from history; review and rotate them before publishing.

## 11. Read connection settings

**File:** `src/ecommerce_analytics/config.py`.

DbConfig.from_env reads DB_HOST, DB_PORT, DB_NAME, DB_USER and DB_PASSWORD. db_url uses SQLAlchemy's URL builder, which safely handles special characters in passwords. Avoid manually joining secrets into connection strings.

## 12. Write analytical database access

**File:** `src/ecommerce_analytics/database.py`.

get_engine creates a reusable pool. load_customers includes active non-buyers. load_orders reads the completed-order view. load_purchases groups completed quantities by customer/product. save_results replaces segments and recommendations together inside one transaction, so a failed write cannot leave results from different runs mixed together.

## 13. Calculate RFM

**File:** `src/ecommerce_analytics/rfm.py`.

R is days since the last purchase, F is distinct completed-order count, and M is completed-order spend. Merge these measures into the full customer list. _score_quartiles uses percentile ranks to assign scores from one to four; recency is reversed because fewer days is better.

segment_customers applies rules in order. No-purchase customers or customers beyond the inactivity threshold are Inactive. Otherwise strong R/F/M scores give VIP; at least two orders and a score sum of seven gives Regular; the remainder are Occasional. Checking inactivity first prevents an old high spender being called VIP. A non-buyer's recency uses join date, but zero frequency still makes the segment Inactive.

## 14. Build explainable recommendations

**File:** `src/ecommerce_analytics/recommendations.py`.

recommend_products pivots purchases into a customer/product matrix, turns quantities into bought/not-bought values and computes cosine similarity. A product's score combines similar customers' preferences. Owned products are excluded; remaining positive scores are ranked.

An internal explanation identifies a contributing customer. The new public API uses a more general explanation so it does not expose another customer's code. The original algorithm cannot personalize a shopper without purchase history; the extension adds a popularity/catalog fallback rather than rewriting the batch algorithm.

## 15. Connect the analytical workflow

**File:** `src/ecommerce_analytics/pipeline.py`.

run_analytics reads data, calculates RFM/recommendations, optionally writes MySQL result tables and exports CSVs. make_parser defines --as-of, --top-n and --no-write. main runs the chosen options.

Use a fixed analytical date for repeatable presentations. --no-write skips database replacement but still refreshes CSVs. The pipeline is a batch operation; the API reads its saved output instead of rebuilding the similarity matrix on every request.

## 16. Add easy launchers

**Files:** `run_pipeline.py`, `src/ecommerce_analytics/__main__.py`, `demo.py`, `demo.bat`.

The launchers call existing functions rather than duplicate their logic. run_pipeline.py is beginner-friendly; python -m ecommerce_analytics is the package form. The demo shows segments, high-value customers and C101 recommendations without resetting the database.

## 17. Add numbered question commands

**Files:** `questions.py`, `questions.bat`, `docs/QUESTION_COMMANDS.md`.

Use `questions.bat list`, `questions.bat all` or a question number. For example, question 14 asks what C101 should buy next. This makes a viva/demo easier while retaining the same underlying SQL/Python calculations.

## 18. Test the original logic

**Files:** `tests/test_rfm.py`, `tests/test_recommendations.py`.

Small synthetic tables have understandable expected results. Test segmentation and recommendation behavior, including exclusion of owned products. These tests run without MySQL and distinguish algorithm bugs from connection/setup problems.

## 19. Finish the original setup and learning guides

**Files:** `scripts/bootstrap_windows.ps1`, `docs/PROJECT_WALKTHROUGH.md`, `docs/DEMO_GUIDE.md`, `reports/.gitkeep`.

The bootstrap script creates the Python environment. The walkthrough explains SQL/analytics and the demo guide provides presentation steps. .gitkeep preserves an empty reports folder while generated CSVs remain ignored. At this point the original analytics system is complete. The remaining steps extend it into the web application.

## 20. Plan the extension around the existing database

**Source:** `ecommerce_project_enhancement_roadmap.md`.

Reuse customer/product/order tables and add web-specific tables beside them. The new application needs an API, authentication, React pages, carts/orders, event tracking, migrations and operational checks. A separate shop database would lose the connection to the original analytics project.

Use short, meaningful function names: auth.login, orders.place, shop.catalog, shop.basket. A module provides context, so functions do not need long repeated prefixes. Keep old public analytical names compatible with launchers and tests.

## 21. Add backend dependencies

**Files:** `backend/requirements.txt`, `backend/__init__.py`, `backend/app/__init__.py`.

FastAPI handles routing, Pydantic validates data, SQLAlchemy handles SQL/transactions, Alembic versions schema changes, pwdlib/Argon2 hashes passwords, and PyJWT signs tokens. Uvicorn serves requests. pytest/httpx support tests, Ruff/Black check source and pip-audit checks dependencies.

## 22. Centralize settings and connections

**Files:** `backend/app/core/config.py`, `backend/app/core/db.py`.

Settings.read loads a long JWT key, allowed origins and secure-cookie setting. It accepts DATABASE_URL or reuses the original DB_* variables. connect creates a pooled engine. SQLite supports isolated tests and a small web smoke demo; MySQL remains the full project database and is required for the original analytical views/pipeline.

## 23. Describe tables for the API

**File:** `backend/app/models/tables.py`.

Keep original column names and match MySQL unsigned key types. Add web_accounts for credentials/roles, web_sessions for revocable refresh sessions, web_cart, web_order_keys, web_events and web_limits. Unique constraints prevent repeated cart rows, repeated order keys and repeated clicks on one impression.

This is the web query model, not a replacement for the complete original schema. Reviews and customer_segments remain part of the original SQL baseline. Never accept an autogenerated migration that drops old analytical tables merely because the web API does not query them directly.

## 24. Introduce safe upgrades

**Files:** `alembic.ini`, `backend/migrations/env.py`, `script.py.mako`, `versions/001_original.py`, `versions/002_web.py`.

Revision 001 creates missing original tables/views or adopts an existing original schema without running DROP TABLE. Revision 002 adds the web tables, confirmed order status and a product-price index. Run alembic upgrade head; Alembic records which revisions have run.

Back up existing data and test on a copy. MySQL DDL is not generally rollback-safe, and destructive downgrade is deliberately refused. Keep the original SQL baseline stable after deploying migrations; later schema changes belong in new revision files.

## 25. Make demo setup repeatable

**File:** `backend/seed.py`.

seed loads original demo rows only if the customer table is empty. It preserves existing data; SQLite receives a smaller fixed catalog for tests. account deliberately enables web access for a seeded customer using a locally supplied DEMO_PASSWORD and selected role. Public registration cannot claim an existing customer's email or select admin access.

Use `python -m backend.seed --account aarav@example.com --role admin` only after setting the local demo password. It refuses to silently replace existing credentials.

## 26. Define the API contracts

**File:** `backend/app/schemas/data.py`.

Register requires email, name, location and a strong password. Cart quantities are integers from one to 99. Prices use Decimal with two decimal places. Unknown input fields are rejected, so a client cannot inject role=admin or a fake cart price. Product price must cover cost.

Output schemas omit hashes, refresh tokens and product cost. They also generate usable Swagger examples and field constraints. A browser receives exactly the data it needs rather than every database column.

## 27. Implement security primitives

**File:** `backend/app/core/security.py`.

digest hashes refresh tokens. issue creates an access JWT and refresh cookie. read checks the signature, issuer, audience, expiry, token type and live database session. user loads the stored role on each request, allowing role changes/revocation to take effect immediately.

throttle uses expiring database counters shared by API workers. Keys are hashed instead of storing raw client addresses. Authentication is limited by peer address and events by customer. A dummy hash makes nonexistent-account verification follow the same expensive password-check path.

## 28. Implement auth business rules

**File:** `backend/app/services/auth.py`.

register creates a customer, Argon2 hash and session together. login verifies the hash and active flag. refresh locks the session, checks the presented token hash and rotates it. logout deletes the session, making earlier access tokens invalid too.

Access JWTs last 15 minutes and remain in browser memory. Refresh tokens last seven days and live in HttpOnly, SameSite=Strict cookies, Secure on HTTPS deployments. The database stores the hash, not the original refresh secret.

## 29. Write catalog and recommendation queries

**File:** `backend/app/repositories/shop.py`.

catalog applies name/category/price/availability filters, an allowlisted sort and database pagination. popular computes sold units from completed orders. basket joins cart rows with current names/prices. suggestions reads saved collaborative recommendations, excludes owned/unavailable products and fills gaps using popularity/catalog fallback.

Search parameters are bound and wildcard characters are escaped. Do not concatenate browser text into SQL. Substring search can still scan rows; an index does not magically accelerate every possible %text% condition.

## 30. Implement carts and orders

**File:** `backend/app/services/orders.py`.

lock serializes one customer's cart changes. edit_cart checks requested quantity and stock. place first checks the customer-scoped idempotency key, then locks products in ID order, conditionally reduces stock, writes order lines with current prices, inserts a pending COD payment and purchase events, saves the retry key and clears the cart.

All those changes share one transaction. A failure restores everything. detail filters by ownership; history loads page headers/lines in batches to avoid N+1 reads. status permits only valid progressions and restores stock once on cancellation. Delivery completes the demo COD payment. There is no live payment gateway.

## 31. Add reusable route dependencies

**File:** `backend/app/routes/deps.py`.

db yields a transaction-scoped connection and rolls back on exceptions. current requires a valid bearer session. admin requires the current stored admin role. Reusing them prevents endpoints from implementing inconsistent authentication rules.

## 32. Add authentication endpoints

**File:** `backend/app/routes/auth.py`.

Expose register, login, refresh and logout. guard checks Origin and rate limits before expensive password verification. Handlers validate inputs, call the auth service and return typed outputs. The application adds the /api/v1 prefix.

## 33. Expose shop and admin operations

**File:** `backend/app/routes/shop.py`.

Add catalog/categories, current profile, orders, recommendations, cart and events. Customer identity comes from the verified token, not a body parameter. Unowned and missing order IDs both return 404. Admin endpoints manage products and order statuses and expose event counts/CTR.

A click must reference the same customer's impression for the same product. A unique constraint prevents that impression being clicked repeatedly to inflate CTR. Purchase events count order lines, not settled revenue; the admin report explains this.

## 34. Assemble the application

**File:** `backend/app/main.py`.

create_app joins configuration, connections, CORS, routers and operations routes. Central handlers use one error object. Validation errors contain field paths but do not echo passwords. Unexpected exceptions expose a request ID instead of a stack trace.

JSON logs contain request IDs, route templates, status and elapsed milliseconds. They avoid request bodies, tokens, emails and SQL exception text. /health checks the process; /ready checks access to a migrated database table. /docs and /openapi.json describe the running API.

## 35. Test backend behavior

**Files:** `backend/tests/conftest.py`, `backend/tests/test_api.py`, `backend/mysql_check.py`.

Fixtures create isolated data. Tests cover hashing, invalid passwords/roles, filters, pagination, ownership, quantity validation, rollback, duplicate orders, token expiry, cancellation, rate limits and events. The real MySQL check exercises registration, checkout, retry and recommendations.

That integration command creates test customers/orders, so use a disposable database. The original analytical unit tests remain in the same pytest run.

## 36. Configure React and TypeScript

**Files:** `frontend/package.json`, `package-lock.json`, `tsconfig.json`, `vite.config.ts`, `eslint.config.js`, `index.html`, `.env.example`.

React renders the interface; TypeScript checks shapes; Vite serves/builds it; Router chooses pages; TanStack Query caches API data. Strict typing is enabled. Vite proxies /api to port 8000. The lockfile records installed versions. A vulnerable Vitest dependency was upgraded during the audit.

Only the API URL belongs in frontend configuration. Database credentials do not.

## 37. Define shared frontend types

**File:** `frontend/src/types/index.ts`.

Product, Category, User, Token, CartItem, Cart, Order, Rec and Page mirror the API. Money arrives as decimal strings. Browser conversion is for display only; the server performs authoritative arithmetic. Shared types avoid widespread any and repeated incompatible response definitions.

## 38. Build one HTTP client

**File:** `frontend/src/api/client.ts`.

send attaches the memory token/cookies, parses JSON and turns API errors into readable exceptions. A protected 401 triggers one refresh and one retry. refresh shares a pending promise to prevent simultaneous calls from rotating the same cookie within one page. post is a small convenience wrapper.

This centralization keeps fetch/error logic out of every product card and form.

## 39. Separate auth state from server state

**File:** `frontend/src/hooks/auth.tsx`.

AuthProvider tracks the user and initial session readiness. A page reload restores the session through the refresh cookie. accept installs a successful login; logout calls the API before clearing state. Both clear query caches to prevent data from the previous account remaining visible.

Passwords and access tokens never enter localStorage. Only UI preferences will be stored there. Multiple independent tabs can still race a refresh rotation; a losing tab may need to sign in again.

## 40. Create reusable interface components

**Files:** `frontend/src/components/ui.tsx`, `layout.tsx`.

Loading, ErrorBox and Empty handle request states. Card and Grid display products. Pager enforces page boundaries. Dialog uses native showModal for keyboard focus containment and restores prior focus when closed. Art uses small SVG illustrations instead of remote product photos.

Layout provides navigation, account actions, a skip link and footer. Only the compact-card preference goes in localStorage. DailyNest is the demonstration storefront's visual name; the underlying project remains Smart E-Commerce Analytics.

## 41. Build home, catalog and search

**File:** `frontend/src/pages/catalog.tsx`.

Home loads popular products and links to personal picks. Catalog stores filters in URL parameters so refresh and bookmarked links preserve them. Search waits 350 milliseconds after typing. Category, availability, price and sort changes reset pagination.

The API loads a bounded page; the browser never downloads the entire catalog to filter it. Loading/error/empty states reuse shared components. The hero artwork is built with CSS and does not depend on an external image service.

## 42. Build login, registration and profile

**File:** `frontend/src/pages/account.tsx`.

Forms have visible labels, autocomplete hints, required fields, email validation and password guidance. Server validation remains authoritative. Successful login/register updates AuthProvider and routes to products. Profile shows current customer details and an admin link where appropriate.

Hiding a link is not authorization; backend role checks protect the actual data/actions.

## 43. Build product details and cart

**File:** `frontend/src/pages/shop.tsx`, especially Detail, Cart and BagItem.

Detail loads one product and stock, accepts quantity and adds through the API. Anonymous shoppers go to login. Cart loads persistent database rows, updates quantities and removes items. Totals come from the server.

Checkout explains demo cash on delivery. The active page holds one UUID retry key and disables submission while pending. Retrying a failed response uses the same key. The backend still enforces stock and idempotency; a disabled button alone is not protection.

## 44. Build order history and recommendations

**File:** `frontend/src/pages/shop.tsx`, especially Orders, OrderDetail, Recommendations and Pick.

Orders paginates history. OrderDetail requests the owned order. Recommendations displays a reason for every pick. Pick uses IntersectionObserver to record an impression only when at least half the card is visible and references that impression when recording a click.

Tracking failures do not block product navigation. New customers see popularity/catalog fallback while the original batch pipeline continues supplying personalized saved rows.

## 45. Build admin controls

**File:** `frontend/src/pages/admin.tsx`.

Show CTR/event counts, paginated inventory and orders. A shared dialog edits or creates products. Status buttons expose valid next states, and the backend revalidates them. Product cost must be explicitly supplied during edits rather than leaked in public catalog responses.

Admin code is lazy-loaded because most shoppers never need it. This is a small measurable bundle improvement without adding a separate application.

## 46. Connect pages and query policies

**File:** `frontend/src/main.tsx`.

Mount QueryClientProvider, AuthProvider and Router once. Guard waits for session restoration, redirects anonymous users and restricts admin pages. Cache GET data for one minute, retry only network/server failures at most twice and never automatically retry mutations.

Unknown URLs get a helpful route back to the collection. Suspense handles loading the admin module.

## 47. Style and make the pages accessible

**File:** `frontend/src/style.css`.

Use warm neutrals, green actions, consistent spacing and responsive grids. Desktop cards use four columns and mobile cards use two. Forms and cart layouts stack on narrow screens. Decorative illustrations are hidden from assistive technology; product links have meaningful accessible names.

Visible focus states, headings, labels, status/error announcements, a skip link and native dialogs support keyboard use. Reduced-motion preferences disable animation. Automated checks found low-contrast support text; it was darkened rather than suppressing the findings.

## 48. Test components and real browser flows

**Files:** `frontend/tests/setup.ts`, `ui.test.tsx`, `forms.test.tsx`, `tests/e2e/store.spec.ts`, `playwright.config.ts`.

Component tests cover loading/errors, empty navigation, keyboard pagination, recommendation reasons and form validation. Playwright opens a real browser and exercises registration, logout/login, searching, filter persistence, adding a product, checkout, history and recommendations.

Axe checks rendered pages, and mobile tests check horizontal overflow. Screenshots in docs/screenshots come from the running app. Automated checks cannot replace a human screen-reader review, so that limitation remains documented.

## 49. Package separate services

**Files:** `backend/Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf`, `.dockerignore`, `docker-compose.yml`.

Python serves the API and retains the original analytical package. Node builds the frontend; Nginx serves it and proxies /api. MySQL has a persistent volume. A one-shot migration service must finish before the backend starts; health checks gate startup.

Nginx caches content-hashed assets long-term, HTML revalidates and API responses are no-store. There is no service worker or offline checkout, because stale stock/session information would be misleading. IndexedDB, Redis and PWA features in the roadmap are conditional, not automatically useful additions.

## 50. Automate checks with CI

**File:** `.github/workflows/ci.yml`.

The workflow starts MySQL, runs backend checks/tests, applies migrations, seeds data, runs the original pipeline and MySQL integration check, checks/builds the frontend, runs Playwright, audits dependencies and builds Docker images. It retains failure traces.

The workflow is prepared locally. It has not been pushed or observed running on GitHub, so no remote green badge or public deployment is claimed.

## 51. Measure before adding infrastructure

**Files:** `backend/profile.py`, `docs/VERIFICATION.md`.

Time representative requests and inspect EXPLAIN for actual catalog predicates. History uses batched line reads, the API paginates, the browser debounces search and admin code loads lazily. Those choices each solve a specific problem.

Lighthouse identified blocking third-party font CSS, so the same families were bundled locally with Fontsource. A tiny demo cannot establish production capacity. Redis, full-text indexing, more workers or complex caching should follow measurements on realistic data and traffic. The verification report records what was actually measured and tested.

## 52. Complete the documentation

**Files:** `README.md`, `docs/API.md`, `docs/ARCHITECTURE.md`, `docs/DEPLOYMENT.md`, `docs/ROADMAP_STATUS.md`, `docs/VERIFICATION.md`, `CONTRIBUTING.md`.

README is the quick setup guide. API explains contracts/examples. Architecture explains relationships and transaction flow. Deployment records deferred hosting work. Roadmap status separates implementation from conditional/manual/deferred items. Verification records observed results. This numbered guide explains both generations of the project.

## 53. Run the finished system

1. Install dependencies and configure ignored .env.
2. Select/create MySQL, run Alembic migrations and seed an empty demo database.
3. Run the original pipeline to populate collaborative recommendations.
4. Start Uvicorn and Vite, or use Docker Compose.
5. Register a shopper, browse/filter, add a product and place a demo order.
6. Open history and recommendations; a new shopper gets fallback picks.
7. Deliberately enable a seeded admin account to manage products/orders and inspect CTR.
8. Run automated checks before further changes.

Exact commands are in README. Both the original command-line demonstration and the new storefront remain available.

## 54. Explain it in an interview

“I began with normalized MySQL tables and constraints because customers, products and orders need consistent relationships. I added SQL views and business queries, then Pandas RFM segmentation and cosine-similarity recommendations. I extended the same database with FastAPI and React/TypeScript. Accounts use Argon2, short-lived JWTs and rotating refresh sessions. Checkout uses transactions, row locks and idempotency keys. Tests cover ownership, stock failure, retries and the browser journey. Migrations, Docker and CI support reproducible setup. Public deployment is a separate next step.”

Demonstrate the claim: show a business query, a CSV, an explained pick, invalid quantity rejection, an order replay returning the same ID and a cross-customer order request being refused. Actual evidence is more useful than listing libraries.

## 55. Know the boundaries

This educational application has no live payment processor, shipping integration, email verification, email password-reset flow, refunds after shipping, image uploads or public deployment. These were not faked. The roadmap's optional offline/PWA/storage/cache features are deferred unless a real need appears.

Production also needs HTTPS, backup/retention policy, recovery procedures and realistic traffic testing. Read ROADMAP_STATUS and VERIFICATION before describing a feature as production-verified. The aim is a coherent extension of the original SQL work with clear evidence and understandable code.
