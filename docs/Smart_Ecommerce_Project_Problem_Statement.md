# Smart E-Commerce Project Scope and Design Notes

## Project purpose

I built this self-directed project to connect relational database design and SQL analysis with Python customer analytics. I later extended it into DailyNest, a FastAPI and React storefront that uses the same e-commerce data model.

The project explores a practical question: what do customers buy, how valuable are they based on observed history, what products might be relevant next, and which products or customer groups deserve attention?

## Scope

The analytics portion stores customers, categories, products, orders, order items, and payments in MySQL. SQL views and queries summarize customer spending, completed-order counts, average order value, recency, category preferences, product sales, gross profit, co-purchases, monthly trends, and recorded product interactions.

The Python pipeline loads eligible customer and purchase data, prepares it with Pandas, calculates Recency, Frequency, and Monetary scores, assigns customer segments, and creates explainable collaborative-filtering recommendations. It saves analytical results to MySQL and CSV reports.

The DailyNest extension adds a FastAPI backend and React/TypeScript storefront. It supports accounts, catalog search and filters, recommendations, persistent carts, order history, admin product controls, event tracking, and demonstration checkout.

## Main design choices

- Relational tables and keys keep business records connected.
- SQL views centralize reusable order and customer calculations.
- RFM scores use ranked quartiles and transparent segment rules.
- Customer-based collaborative filtering uses purchase overlap and cosine similarity.
- Product prices and stock are validated by the backend during checkout.
- Database transactions and customer-scoped idempotency keys protect order creation and retries.
- Migrations extend the original database without requiring a reset.

## Boundaries and limitations

Customer lifetime value describes observed historical spending, not a prediction. Recommendation results are batch-generated; the API filters saved results and uses popularity or catalog fallbacks when history is limited. The dense customer similarity calculation is intended for a small demonstration dataset and would need a scalable method for larger data.

Checkout is a pending cash-on-delivery demonstration. There is no live payment provider, shipping integration, or public deployment. Remote GitHub workflow execution, production load testing, human screen-reader review, and hosted monitoring are not claimed as completed.

## Main project components

- `sql/`: schema, sample data, views, and business analysis queries.
- `src/ecommerce_analytics/`: database access, RFM, recommendation, and pipeline code.
- `backend/`: API routes, authentication, services, migrations, and tests.
- `frontend/`: DailyNest React application and browser/component tests.
- `docs/`: setup, architecture, verification, walkthrough, and report material.

See `README.md` for setup and run instructions, `docs/ARCHITECTURE.md` for data flows, and `docs/ROADMAP_STATUS.md` for implementation and deferred work.
