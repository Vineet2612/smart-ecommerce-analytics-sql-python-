# Deployment preparation (publishing deferred)

The user chose to deploy and update GitHub later. No live URL, pushed commit, public database, repository rename, profile pin or production deployment is claimed here. GitHub Pages alone cannot host a Python API or MySQL server.

## Before the first public deployment

1. Choose an application host capable of running the API container and a managed MySQL database. Choose a static/container host for the frontend. Prefer a same-origin reverse proxy for `/api` so the Strict refresh cookie works without third-party-cookie dependence.
2. Back up any existing SQL database. Restore a staging copy first. Do not run `sql/setup.sql` on an upgraded database; it is the old destructive demo reset.
3. Configure `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, a random `JWT_SECRET`, explicit `CORS_ORIGINS`, and `COOKIE_SECURE=true` using the hosting secret manager.
4. Run `alembic upgrade head` once as a release job before accepting traffic. The application's runtime user should have only the database permissions it needs; migration credentials can be separate.
5. Enable HTTPS at the public ingress, redirect HTTP to HTTPS, and configure HSTS after checking the HTTPS/domain setup. The local Nginx config intentionally does not claim that localhost uses TLS.
6. Configure the trusted proxy chain before relying on client IP rate limits. Do not trust arbitrary forwarded headers from the public internet. The default app uses the immediate peer address; the bundled proxy therefore shares a limit across proxied clients. Use ingress-level per-client limits at scale.
7. Run the integration and browser suites against staging. Check register/login/refresh/logout, stock conflicts, checkout retries, mobile views and an admin status change.
8. Enable logs/alerts from HTTP status and latency fields. Configure database backups, log retention, resource limits, secret rotation and expired-session/event retention according to the deployment.
9. Seed only demo data intended to be public. Create demo credentials through the explicit local command and set the password in the secret manager, not README or source.
10. Add the verified frontend URL and API docs URL to README. Add screenshots from that deployment if the data/layout differs.

## GitHub presentation later

The existing remote is `Vineet2612/smart-ecommerce-analytics`; keeping it preserves the original project's identity. Suggested description: “MySQL customer analytics extended with a FastAPI backend and React storefront, explainable recommendations, transactional checkout and automated tests.” Suggested topics: `mysql`, `sql`, `python`, `fastapi`, `react`, `typescript`, `ecommerce`, `recommendation-system`.

Run the new Checks workflow after pushing. It is configured locally, not yet observed running on GitHub. A badge belongs in README only when the workflow exists on the remote. Pinning the repository is a later manual/account action. For future changes, use a small branch and PR with the behavior change and test results.

The old tracked `env` file was moved to ignored `.env` locally to keep settings out of future commits. If real credentials were ever pushed in the old file, rotate those credentials and review repository history before publishing; deleting the current file does not erase old commits.
