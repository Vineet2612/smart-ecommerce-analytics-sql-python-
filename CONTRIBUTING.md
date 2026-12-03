# Contributing

Keep this repository an extension of the original SQL analytics project. Preserve existing database names and CLI behavior unless a migration and compatibility note explain the change.

1. Create a small branch for one feature or bug fix.
2. Use short, meaningful names (`place`, `detail`, `refresh`), not cryptic single-letter function names.
3. Keep request validation in schemas, authentication in core/dependencies, business rules in services, and SQL in repositories or the data-access parts of transaction services.
4. Add an Alembic revision for schema changes. Never edit deployed data by rerunning the legacy SQL reset.
5. Run `pytest`, Ruff, Black, frontend lint/typecheck/tests/build and the relevant Playwright flows. Use an isolated MySQL database for integration checks.
6. Update the numbered build guide and requirement status when behavior changes.
7. In your PR, explain the problem, resulting behavior, test evidence and any migration steps. Do not commit `.env`, database files, caches or generated test traces.

The database stores business facts in decimal columns. Never accept client-calculated prices, bypass ownership checks, or make arbitrary status changes that could restore stock twice. Browser code must call the REST API and must not contain database credentials.
