# Verification record

Verified during this extension on Windows, using an isolated MySQL 8.0.42 instance on loopback port 3307. The user's existing database was not reset or used for destructive tests. Public deployment is deferred.

## Functional checks

| Check | Observed result |
|---|---|
| Original + backend pytest | 20 passed: original algorithms, authentication, ownership/admin restrictions, invalid input, filters/pagination, cart, transactional rollback, duplicate/concurrent retries, events, expiry, admin editing and migration reruns |
| Real MySQL API check | Registration, cart, two simultaneous requests with the same order key, later retry and recommendations passed; all retries returned the same order |
| Fresh MySQL migration | Original tables/views plus web extension created and seeded successfully |
| Existing MySQL upgrade | Preserved all 13 original customers, 16 products, 26 orders and 25 completed-order view rows; second upgrade made no changes |
| Original pipeline after migration | Read 14 customers/25 completed orders in the then-current test database; wrote 14 segments and 51 recommendations plus CSV reports |
| Frontend unit/component tests | 5 tests cover states, keyboard pagination, recommendation reason and form validation; single-thread worker configuration avoids Windows fork startup pressure |
| Playwright | 2 end-to-end tests passed: complete register/login/browse/cart/order/history/recommendation flow; desktop/mobile layout and automated accessibility |
| TypeScript / frontend production build | Passed; separate lazy admin chunk generated |
| ESLint | Passed |
| Ruff / Black | Passed for backend source |
| mypy | Passed for Pydantic schema module; not a claim of fully typed SQLAlchemy service code |
| npm audit | No known vulnerabilities after upgrading Vitest to a patched release |
| pip-audit | No known vulnerabilities after updating pip/pytest; audit reports are ignored local artifacts |

Two upstream FastAPI/Starlette test-client deprecation warnings were observed; they do not fail the tests. An initial Windows Vitest fork startup timeout was treated as an infrastructure failure, not a test pass, and the runner was changed to one thread worker. Automated accessibility findings were corrected rather than suppressed.

The current DailyNest layout screenshots are `docs/screenshots/dailynest-desktop.png` and `docs/screenshots/dailynest-mobile.png`. They were captured with sample API data for visual layout checks; they do not verify backend checkout. Earlier browser flow and accessibility checks are recorded separately above. Product art is illustrative SVG/CSS, not real product photography. A human screen-reader review has not been performed.

## Local API measurements

`python -m backend.profile` issued ten requests per endpoint against the small MySQL demo catalog. Times include local test-client overhead; these are not production benchmarks.

| Endpoint | Median | Maximum |
|---|---:|---:|
| Available products, ascending price | 28.84 ms | 435.98 ms (includes initial connection/startup) |
| Product substring search for Mouse | 31.93 ms | 41.44 ms |
| Categories | 17.91 ms | 21.34 ms |

EXPLAIN for active products in a bounded price range selected `ix_web_products_price`, access type `range`, with `Using index condition` and seven estimated rows. Substring search does not claim equivalent index efficiency. The catalog is small, so no Redis or extra cache layer was justified.

The production build's main JavaScript chunk was approximately 328.63 kB (103.62 kB gzip), the admin chunk 4.56 kB (1.63 kB gzip), and final CSS including local font declarations 19.68 kB (7.60 kB gzip). Content-hashed assets receive long cache lifetimes in the Nginx configuration; private API responses use no-store.

## Lighthouse and the resulting change

An initial mobile Lighthouse run on the production preview scored performance 52, accessibility 100 and best practices 96. It measured FCP/LCP around 3.2 seconds, total blocking time 1,540 ms and layout shift 0.012 under simulated mobile throttling on this Windows machine. These numbers are not a hosted-production guarantee.

The report identified an external Google Fonts stylesheet as a blocking request. Both font families were subsequently bundled with the app through Fontsource, removing that external request and allowing a same-origin-only font/style security policy. The final build also emits approximately 61.77 kB of Latin font files (other character subsets are only downloaded if needed). Final production screenshots were refreshed and inspected after this change. The initial best-practices deduction included an auth-refresh request from a preview origin that was not in the API's allowed origins; normal development uses the configured origin. An anonymous refresh can legitimately return 401.

## Not claimed as verified

- Docker runtime/image startup: Docker was unavailable locally. Compose files and CI image-build steps are prepared.
- GitHub Actions execution: workflow exists locally, but no push or remote run was requested.
- Production deployment, HTTPS, public demo URL and managed database: explicitly deferred by the user.
- Human screen-reader testing, production load/soak tests, hosting-level alerts and backup/restore drills.
- Offline/PWA behavior: no service worker or offline API cache is implemented; these roadmap features are conditional.

Run the commands in README to reproduce the checks. MySQL/browser integration checks deliberately create test accounts/orders, so use a disposable database.
