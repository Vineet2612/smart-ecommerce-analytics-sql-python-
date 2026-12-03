# Smart E-Commerce Project — Enhancement Roadmap

> Implementation record: see [docs/ROADMAP_STATUS.md](docs/ROADMAP_STATUS.md), [verification](docs/VERIFICATION.md), and the [55-step build guide](docs/BUILD_FROM_START.md). This original requirements checklist is preserved; deployment and GitHub changes are deferred by request.

> This roadmap contains **only new work to add** to the existing project. It intentionally excludes already-completed work such as the existing MySQL schema/database design, Python–MySQL pipeline, advanced SQL, recommendation logic, RFM segmentation, CSV/report generation, and current core Python unit tests.

## P0 — Highest-Priority Upgrades

### 1. Add a FastAPI REST Backend
- [ ] Wrap the existing Python/MySQL logic behind a FastAPI application.
- [ ] Organize code into `routes/`, `schemas/`, `services/`, `repositories/`, `models/`, and `core/`.
- [ ] Add API versioning such as `/api/v1/...`.
- [ ] Add Pydantic request/response schemas.
- [ ] Add centralized exception handling.
- [ ] Return consistent HTTP status codes and error objects.
- [ ] Add pagination, filtering, and sorting for list endpoints.
- [ ] Expose Swagger/OpenAPI documentation.

#### Minimum endpoints
- [ ] `POST /api/v1/auth/register`
- [ ] `POST /api/v1/auth/login`
- [ ] `POST /api/v1/auth/refresh`
- [ ] `GET /api/v1/products`
- [ ] `GET /api/v1/products/{id}`
- [ ] `GET /api/v1/categories`
- [ ] `GET /api/v1/customers/me`
- [ ] `GET /api/v1/customers/me/orders`
- [ ] `GET /api/v1/customers/me/recommendations`
- [ ] `GET /api/v1/cart`
- [ ] `POST /api/v1/cart/items`
- [ ] `PATCH /api/v1/cart/items/{id}`
- [ ] `DELETE /api/v1/cart/items/{id}`
- [ ] `POST /api/v1/orders`
- [ ] `GET /api/v1/orders/{id}`

#### Acceptance criteria
- [ ] Frontend never connects directly to MySQL.
- [ ] Every user-facing action goes through the REST API.
- [ ] Invalid requests return meaningful validation errors.
- [ ] Swagger docs are usable without reading source code.

---

### 2. Add Authentication and Authorization
- [ ] Add registration and login.
- [ ] Hash passwords with Argon2 or bcrypt.
- [ ] Add JWT access tokens.
- [ ] Add refresh-token flow.
- [ ] Add token expiration and logout/revocation handling.
- [ ] Add protected routes.
- [ ] Add role-based access control for at least `customer` and `admin`.
- [ ] Prevent users from accessing another customer's private data.
- [ ] Add password-strength validation.
- [ ] Add rate limiting for auth endpoints.

#### Acceptance criteria
- [ ] Passwords are never stored in plaintext.
- [ ] Protected endpoints reject unauthenticated requests.
- [ ] A customer cannot access another customer's orders by changing an ID.
- [ ] Admin-only actions are blocked for normal users.

---

### 3. Build a React + TypeScript Frontend

#### Setup
- [ ] Use React + TypeScript + Vite.
- [ ] Add React Router.
- [ ] Create a reusable API client.
- [ ] Use environment-based API configuration.
- [ ] Create shared TypeScript types for API responses.
- [ ] Avoid widespread use of `any`.

#### Pages
- [ ] Login.
- [ ] Registration.
- [ ] Home.
- [ ] Product listing.
- [ ] Product details.
- [ ] Search results.
- [ ] Cart.
- [ ] Checkout/order confirmation.
- [ ] Order history.
- [ ] Recommendations.
- [ ] Customer profile.
- [ ] Basic admin product/order page.

#### Reusable components
- [ ] Navbar.
- [ ] Product card.
- [ ] Product grid.
- [ ] Search box.
- [ ] Filters.
- [ ] Pagination.
- [ ] Cart item.
- [ ] Recommendation card.
- [ ] Loading skeleton.
- [ ] Error component.
- [ ] Empty-state component.
- [ ] Modal/dialog.
- [ ] Reusable accessible form controls.

#### Acceptance criteria
- [ ] Responsive on desktop and mobile.
- [ ] Loading, empty, error, and success states are handled.
- [ ] API errors do not crash the UI.
- [ ] Components are reused instead of copied.

---

### 4. Add Proper Frontend Data Fetching and State Management
- [ ] Use TanStack Query for server state.
- [ ] Cache product and category queries.
- [ ] Invalidate relevant caches after mutations.
- [ ] Add safe retry behavior for GET requests.
- [ ] Separate auth state from server data.
- [ ] Persist only lightweight non-sensitive UI preferences in `localStorage`.
- [ ] Avoid storing sensitive tokens unnecessarily in browser storage.

---

### 5. Add Product Search, Filtering, Sorting, and Pagination
- [ ] Search by product name.
- [ ] Filter by category.
- [ ] Filter by price range.
- [ ] Filter by availability.
- [ ] Sort by price, popularity, newest, and relevance where useful.
- [ ] Implement server-side pagination.
- [ ] Add debounced search.
- [ ] Reflect filters in URL query parameters.

#### Acceptance criteria
- [ ] Large datasets are not loaded fully into the browser.
- [ ] Search does not fire on every keystroke.
- [ ] Filters survive refresh through URL state.

---

### 6. Add Shopping Cart and Order Workflow
- [ ] Add persistent cart.
- [ ] Add quantity updates.
- [ ] Validate quantities.
- [ ] Calculate prices and totals on the backend.
- [ ] Validate inventory before order creation.
- [ ] Use a database transaction for order creation.
- [ ] Add order statuses such as `pending`, `confirmed`, `shipped`, `delivered`, and `cancelled`.
- [ ] Add order history.
- [ ] Add order details.

#### Acceptance criteria
- [ ] Browser-sent prices are never trusted.
- [ ] Failed order creation does not leave partial changes.
- [ ] Duplicate order submission is handled safely.

---

### 7. Turn Recommendations into a User-Facing Feature
- [ ] Expose recommendations through a REST endpoint.
- [ ] Show recommendation reasons in the UI.
- [ ] Add cold-start fallback recommendations.
- [ ] Add popular-products fallback for new users.
- [ ] Record recommendation impressions.
- [ ] Record recommendation clicks.
- [ ] Track click-through rate.
- [ ] Add a clear explanation section for each recommendation.

#### Acceptance criteria
- [ ] New users still receive useful recommendations.
- [ ] Recommendation performance can be measured.
- [ ] Explanations are visible to users.

---

## P1 — Strong Engineering Improvements

### 8. Add Product-View and Interaction Tracking
- [ ] Track product views.
- [ ] Track add-to-cart events.
- [ ] Track recommendation clicks.
- [ ] Track purchases/conversions.
- [ ] Store timestamps.
- [ ] Avoid collecting unnecessary personal data.
- [ ] Add a basic event analytics endpoint or admin report.

---

### 9. Add Database Migrations and Better Persistence Engineering
- [ ] Add Alembic migrations.
- [ ] Version all schema changes.
- [ ] Add indexes based on real API query patterns.
- [ ] Add composite indexes only where justified.
- [ ] Add `created_at` / `updated_at` fields where useful.
- [ ] Add connection pooling.
- [ ] Add clear transaction boundaries.
- [ ] Add deterministic seed/demo data.

#### Acceptance criteria
- [ ] A new developer can recreate the database from migrations.
- [ ] Schema changes do not require manual production edits.
- [ ] Common endpoints avoid obvious full-table scans.

---

### 10. Security Hardening
- [ ] Store secrets only in environment variables.
- [ ] Add `.env.example` with no real credentials.
- [ ] Validate and sanitize external input.
- [ ] Keep parameterized database access.
- [ ] Configure CORS explicitly.
- [ ] Add rate limiting.
- [ ] Avoid exposing stack traces to clients.
- [ ] Add security headers at deployment/reverse-proxy level.
- [ ] Audit dependencies.
- [ ] Add authorization tests.
- [ ] Check for common OWASP issues:
  - broken access control
  - injection
  - authentication failures
  - insecure configuration
  - sensitive-data exposure

---

### 11. Expand Testing Beyond Existing Core Unit Tests

#### Backend
- [ ] API integration tests.
- [ ] Authentication tests.
- [ ] Authorization tests.
- [ ] Repository/database tests.
- [ ] Order transaction tests.
- [ ] Invalid-input tests.
- [ ] Recommendation endpoint tests.
- [ ] Pagination/filtering tests.

#### Frontend
- [ ] Vitest + React Testing Library.
- [ ] Test loading/error/empty states.
- [ ] Test forms and validation.
- [ ] Test keyboard interactions.
- [ ] Mock API responses where appropriate.

#### End-to-end
- [ ] Add Playwright tests for:
  - register/login
  - browse products
  - add to cart
  - place order
  - view recommendation
  - view order history

#### Acceptance criteria
- [ ] Critical user flows have automated coverage.
- [ ] Test suite runs in CI.
- [ ] A broken login/order flow fails CI.

---

### 12. Dockerize the Application
- [ ] Add backend `Dockerfile`.
- [ ] Add frontend `Dockerfile`.
- [ ] Add `docker-compose.yml`.
- [ ] Run frontend, backend, and MySQL as separate services.
- [ ] Add health checks.
- [ ] Add persistent MySQL volume.
- [ ] Document environment variables.

#### Acceptance criteria
- [ ] Project starts with a small number of commands.
- [ ] A new developer does not need to install MySQL manually.

---

### 13. Add CI/CD with GitHub Actions
- [ ] Run backend linting.
- [ ] Run backend tests.
- [ ] Run frontend linting.
- [ ] Run TypeScript type checking.
- [ ] Run frontend tests.
- [ ] Build frontend.
- [ ] Build Docker images.
- [ ] Add dependency/security checks where practical.
- [ ] Optionally deploy automatically after merge to `main`.

---

### 14. Deploy It Publicly
Suggested split:
- Frontend: Vercel / Netlify / Cloudflare Pages
- Backend: Render / Railway / Fly.io / similar
- Database: managed MySQL

Tasks:
- [ ] Deploy frontend.
- [ ] Deploy backend.
- [ ] Deploy managed MySQL.
- [ ] Configure production environment variables.
- [ ] Configure production CORS.
- [ ] Enable HTTPS.
- [ ] Run migrations during deployment.
- [ ] Add demo account or seeded demo data.
- [ ] Add live-demo URL to README.

#### Acceptance criteria
- [ ] Recruiter can open and use the application without local setup.
- [ ] Core flows work in production.
- [ ] No credentials are exposed.

---

### 15. Add Logging and Observability
- [ ] Add structured backend logging.
- [ ] Add request/correlation IDs.
- [ ] Log application errors.
- [ ] Never log passwords, tokens, or sensitive customer data.
- [ ] Add `/health`.
- [ ] Add `/ready` if useful.
- [ ] Track API latency/error rate if hosting supports it.

---

### 16. Improve Performance

#### Backend
- [ ] Profile slow endpoints.
- [ ] Remove N+1-style database access.
- [ ] Use pagination consistently.
- [ ] Review slow SQL with `EXPLAIN`.
- [ ] Add caching only after measurement.
- [ ] Consider Redis only if a real use case appears.

#### Frontend
- [ ] Lazy-load routes/components where useful.
- [ ] Optimize images.
- [ ] Add caching for static assets.
- [ ] Debounce search.
- [ ] Reduce unnecessary rerenders.
- [ ] Use loading skeletons.
- [ ] Measure with Lighthouse and browser DevTools.

---

### 17. Add Accessibility
- [ ] Use semantic HTML.
- [ ] Associate labels with inputs.
- [ ] Ensure full keyboard navigation.
- [ ] Add visible focus states.
- [ ] Use correct heading hierarchy.
- [ ] Add meaningful `alt` text.
- [ ] Use ARIA only when semantic HTML is insufficient.
- [ ] Handle modal focus correctly.
- [ ] Check contrast.
- [ ] Test basic screen-reader behavior.
- [ ] Run Lighthouse/axe checks.

#### Acceptance criteria
- [ ] Login, product browsing, cart, and checkout work without a mouse.
- [ ] Major automated accessibility issues are resolved.

---

### 18. Add Browser-Focused Features Where They Make Sense
- [ ] Use `localStorage` for non-sensitive UI preferences.
- [ ] Use `sessionStorage` only for a justified temporary use case.
- [ ] Add IndexedDB only if there is a real offline/large-client-data need.
- [ ] Add a Service Worker only after the normal app is stable.
- [ ] Add safe static-asset caching.
- [ ] Add offline fallback page if implementing PWA behavior.
- [ ] Document cache invalidation behavior.
- [ ] Never cache sensitive API responses carelessly.

#### Optional PWA
- [ ] Web app manifest.
- [ ] Installable app behavior.
- [ ] Offline app shell.
- [ ] Service Worker update flow.

---

### 19. Improve Code Quality

#### Backend
- [ ] Add Ruff or Flake8.
- [ ] Add Black.
- [ ] Add mypy where practical.
- [ ] Keep route handlers thin.
- [ ] Keep business logic in services.
- [ ] Keep DB access in repository/data-access layer.

#### Frontend
- [ ] Add ESLint.
- [ ] Add Prettier.
- [ ] Enable strict TypeScript settings.
- [ ] Avoid duplicated components.
- [ ] Keep API logic separate from UI components.

#### Repository
- [ ] Add pre-commit hooks if useful.
- [ ] Use meaningful commit messages.
- [ ] Remove dead/generated code from Git.

---

### 20. Upgrade Documentation

#### README
- [ ] Project overview.
- [ ] Architecture diagram.
- [ ] Screenshots/GIFs.
- [ ] Live demo link.
- [ ] Tech stack.
- [ ] Features.
- [ ] API docs link.
- [ ] Local setup.
- [ ] Docker setup.
- [ ] Environment-variable docs.
- [ ] Migration instructions.
- [ ] Testing instructions.
- [ ] Project structure.
- [ ] Security/design decisions.
- [ ] Known limitations.
- [ ] Future improvements.

#### Additional docs
- [ ] API flow diagram.
- [ ] Frontend/backend/database architecture diagram.
- [ ] Sample API requests/responses.
- [ ] Contribution guide if public.

---

### 21. Improve GitHub Presentation
- [ ] Use a professional repository name.
- [ ] Add a concise repository description.
- [ ] Add relevant GitHub topics.
- [ ] Pin the repository on your profile.
- [ ] Keep `main` working.
- [ ] Use issues for planned enhancements.
- [ ] Use pull requests for larger self-developed features.
- [ ] Add CI badge.
- [ ] Add live-demo link.
- [ ] Put screenshots near the top of README.

---

## Recommended Final Tech Stack

### Frontend
- React
- TypeScript
- Vite
- React Router
- TanStack Query
- CSS Modules / Tailwind CSS / structured plain CSS
- Vitest
- React Testing Library
- Playwright

### Backend
- Python
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- JWT authentication
- pytest

### Database
- MySQL

### DevOps
- Docker
- Docker Compose
- GitHub Actions
- Cloud deployment

---

## Suggested Final Repository Structure

```text
smart-ecommerce/
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── features/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── types/
│   │   └── utils/
│   ├── tests/
│   ├── package.json
│   └── Dockerfile
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── migrations/
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
├── database/
│   └── seed/
├── docs/
│   ├── architecture/
│   └── screenshots/
├── .github/
│   └── workflows/
├── docker-compose.yml
├── .env.example
├── README.md
└── LICENSE
```

---

## Recommended Build Order

### Phase 1
- [ ] FastAPI setup.
- [ ] MySQL connection through backend.
- [ ] Product/category REST endpoints.
- [ ] Error handling and validation.

### Phase 2
- [ ] React + TypeScript setup.
- [ ] Product list and product detail pages.
- [ ] API integration.
- [ ] Loading/error states.

### Phase 3
- [ ] Registration/login.
- [ ] JWT auth.
- [ ] Protected routes.
- [ ] Role-based authorization.

### Phase 4
- [ ] Search/filter/sort/pagination.
- [ ] Cart.
- [ ] Order creation.
- [ ] Order history.

### Phase 5
- [ ] Recommendation REST endpoint.
- [ ] Recommendation UI.
- [ ] Cold-start fallback.
- [ ] Recommendation interaction tracking.

### Phase 6
- [ ] Integration tests.
- [ ] Frontend tests.
- [ ] Playwright E2E tests.
- [ ] Docker Compose.

### Phase 7
- [ ] CI.
- [ ] Security hardening.
- [ ] Accessibility.
- [ ] Performance work.
- [ ] Logging.

### Phase 8
- [ ] Deployment.
- [ ] Architecture diagrams.
- [ ] Screenshots.
- [ ] Final README.
- [ ] GitHub polish.

---

## Definition of Portfolio Ready

- [ ] Live URL exists.
- [ ] User can register/login.
- [ ] User can browse/search/filter products.
- [ ] User can add products to cart.
- [ ] User can place an order.
- [ ] User can view order history.
- [ ] User can see personalized recommendations with explanations.
- [ ] React/TypeScript frontend uses only REST APIs.
- [ ] FastAPI handles validation, auth, business logic, and persistence.
- [ ] MySQL changes are managed through migrations.
- [ ] Critical flows have automated tests.
- [ ] Project runs locally with Docker Compose.
- [ ] CI runs on GitHub.
- [ ] No secrets are committed.
- [ ] README includes architecture, setup, screenshots, and live demo.
- [ ] Core pages are responsive and keyboard accessible.

---

## Final Project Positioning

After these upgrades, the project should demonstrate:

```text
React + TypeScript
        ↓
REST API / FastAPI
        ↓
Business Logic + Recommendation Service
        ↓
MySQL
        ↓
Tests + Docker + CI/CD + Deployment
```

This makes the project useful for Software Engineer, SDE-1, Full-Stack, Backend, Python, and Frontend applications.
