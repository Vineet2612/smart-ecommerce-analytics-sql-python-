# Enhancement roadmap status

This records what is implemented, what was verified and what remains conditional/deferred. It does not mark hosted production behavior complete merely because source code exists. Public deployment remains deferred.

| Roadmap section | Result and evidence |
|---|---|
| 1. REST backend | Implemented: versioned endpoints, typed inputs/outputs, central errors, bounded product/order pagination, filters/sorts, Swagger. See backend/app. |
| 2. Authentication | Implemented: registration/login, Argon2, JWT, rotating hashed refresh sessions, logout revocation, ownership/admin checks, strength validation, DB-backed auth rate limits. Tested in backend/tests. |
| 3. React/TypeScript | Implemented all requested pages, shared cards/grid, filters, pagination, cart rows, loading/errors/empty states, native dialogs and labeled controls. Search results reuse Catalog. |
| 4. Fetching/state | Implemented TanStack Query, category/catalog caching, mutation invalidation, safe read retries, separate auth state, memory tokens and only a non-sensitive localStorage preference. |
| 5. Search/filter/page | Implemented server search/category/price/stock filters, five sorts, bounded pages, debounce and URL state. Relevance is exact-match-first, not a full-text search engine. |
| 6. Cart/orders | Implemented persistent carts, server totals, transactional stock/order/payment changes, statuses, history/details, idempotency. Tests cover failure rollback and retry. Demo COD, no online payment. |
| 7. Recommendations | Implemented endpoint/UI using original batch results, owned-product exclusion, fallback, public explanations, visible-card impressions, matching clicks and CTR. |
| 8. Interaction tracking | Implemented views, add-to-cart, order-line purchases, impressions/clicks with timestamps, no device fingerprint. Views also feed original product_views. Admin event summary exists. |
| 9. Persistence | Implemented adoption/fresh migrations, query-related indexes, timestamps on new data, pooled connections, bounded transactions and deterministic original seed. Existing rows are preserved. |
| 10. Security | Implemented env secrets, strict input contracts, bound SQL, explicit CORS/origin checks, rate limits, safe errors, proxy security headers and authorization tests. Dependency audits run; deployment HTTPS/proxy policy remains later. |
| 11. Tests | Original plus backend API tests, frontend component/form/keyboard tests, real MySQL smoke, Playwright shopping flows and axe. CI configuration includes critical flow tests. See VERIFICATION for actual results. |
| 12. Docker | Backend/frontend images, separate MySQL service, migration job, volume, health checks and instructions implemented. Docker runtime unavailable locally; image/Compose execution is not claimed as verified here. |
| 13. CI/CD | Checks workflow prepared: backend/frontend lint/types/tests, MySQL pipeline/integration, browser flows, audits and Docker builds. Push/remote execution and optional auto-deploy deferred. |
| 14. Public deployment | Deferred by user: hosting, managed DB, production secrets/CORS/TLS, deployed migrations, demo account, live URL and production flow verification. Deployment guide prepared. |
| 15. Observability | Implemented JSON logs with request ID, route, status and elapsed time; safe error type logging, /health and /ready. Hosted metrics/alerts depend on later deployment. |
| 16. Performance | Implemented bounded SQL, batched order lines, reusable pools, debounced/cached reads, lazy admin route, lightweight vector art and safe static caching. Local API measurements/EXPLAIN and Lighthouse recorded; blocking external fonts replaced with bundled fonts; realistic load and hosted profiling remain future work. |
| 17. Accessibility | Implemented semantic structure, visible labels/focus, native modal focus behavior, reduced motion, mobile layout, keyboard tests and axe checks. Manual screen-reader review is not claimed. |
| 18. Browser features | localStorage contains compact-card preference only. Static hashed assets cache through Nginx; HTML revalidates; API is no-store. sessionStorage/IndexedDB/service worker/PWA are conditional in the roadmap and intentionally omitted without a justified need. |
| 19. Code quality | Ruff, Black, limited mypy, strict TypeScript, ESLint, Prettier, layer boundaries, short descriptive names and ignored generated files. Pre-commit hooks optional; no unsolicited commits were made. |
| 20. Documentation | README, architecture/API flows, sample requests/responses, 55-step original-plus-extension guide, screenshots, environment/migration/tests/Docker/security/limits and contribution guide implemented. Live link correctly omitted until deployment. |
| 21. GitHub presentation | Project code and documentation are being prepared for the existing repository. Profile description/topics/pinning, badges, and public deployment remain separate follow-up work. Existing repository identity is preserved. |

## Remaining acceptance work

- Run Compose/image health checks where Docker is available.
- Push and observe the prepared GitHub workflow; do not claim a green remote workflow before it runs.
- Choose hosting, configure HTTPS/production secrets, deploy and add verified live links.
- Perform a human screen-reader review and representative production load testing.
- Add optional offline/PWA/client storage/Redis only when the product has a demonstrated need.

The project is locally demonstrable. The roadmap's “Portfolio Ready” definition includes a live public URL, so that overall definition remains incomplete until the explicitly deferred deployment work is done.
