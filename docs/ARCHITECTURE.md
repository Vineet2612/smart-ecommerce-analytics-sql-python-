# Architecture and API flows

The website extends the original MySQL/Python analytics project. It uses the same catalog, customer, order, payment, view and recommendation tables. It does not replace the SQL reports.

```mermaid
flowchart TB
    Browser[React + TypeScript / DailyNest storefront] -->|JSON over HTTP| API[FastAPI /api/v1]
    API --> Validation[Pydantic input + response schemas]
    Validation --> Auth[JWT session + ownership + role checks]
    Auth --> Services[Cart / order / auth services]
    Services --> Repo[SQLAlchemy queries and transactions]
    Repo --> DB[(MySQL)]
    DB --> Views[Original analytical SQL views]
    Views --> Python[Pandas RFM and collaborative filtering]
    Python --> Results[(customer_segments + recommendations)]
    Python --> CSV[CSV reports]
    Results --> API
    API --> Events[(web_events)]
    Events --> Admin[Admin event counts and CTR]
```

## Registration, refresh, and logout

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as API
    participant D as MySQL
    B->>A: POST /auth/register (validated form)
    A->>D: Insert customer + Argon2 hash + session
    A-->>B: Access JWT + HttpOnly refresh cookie
    B->>A: GET /cart with bearer JWT
    A->>D: Check live session, role, customer ID
    A-->>B: Only this customer's cart
    B->>A: POST /auth/refresh (cookie)
    A->>D: Lock session; check hash; rotate refresh token
    A-->>B: New access JWT + new refresh cookie
    B->>A: POST /auth/logout
    A->>D: Delete current session
    A-->>B: Clear cookie; existing access JWT is now rejected
```

Access tokens last 15 minutes and stay in JavaScript memory. Refresh tokens last seven days, rotate when used, and are stored only as a hash on the server. Cookies are HttpOnly, SameSite=Strict and Secure when `COOKIE_SECURE=true`. The frontend uses a single shared refresh promise to prevent simultaneous refresh calls from consuming the same cookie. Multiple independent tabs may still race; a losing tab can sign in again. Registration cannot claim an existing SQL customer's email. A deliberate local admin command enables a seeded account.

## Checkout transaction

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as API
    participant D as MySQL
    B->>A: POST /orders + Idempotency-Key
    A->>D: BEGIN; lock customer row
    A->>D: Find an earlier order with this customer/key
    alt already completed
        D-->>A: Existing order
    else new order
        A->>D: Read cart; lock products in ID order
        A->>D: Conditionally decrement stock
        A->>D: Insert order, lines, pending COD payment, purchase events, key
        A->>D: Delete cart rows; COMMIT
    end
    A-->>B: Order confirmation
```

The API uses MySQL READ COMMITTED isolation with explicit customer/product locks. This lets a waiting retry see the first checkout's committed key and emptied cart instead of an older repeatable-read snapshot. A failure rolls back the entire transaction. Prices are read from products and copied into order items as a historical snapshot. The client never chooses the price. A customer-row lock serializes that customer's cart edits and order submissions. Product locks and a conditional stock update protect inventory between different customers. Repeating the same key returns the original order, even after the cart has emptied. A different key represents a different requested order. Keys are scoped to the authenticated customer.

## Tables added

| Table | Purpose |
|---|---|
| `web_accounts` | Argon2 password hashes and server-controlled customer/admin roles |
| `web_sessions` | Revocable sessions and hashed rotating refresh tokens |
| `web_cart` | One persistent row per customer/product |
| `web_order_keys` | Customer-scoped idempotency keys linked to orders |
| `web_events` | View, cart, purchase and recommendation events; no IP/device fingerprint |
| `web_limits` | Shared rate-limit counters with expiring hashed keys |

`orders.status` gains `confirmed`; existing `paid`, `shipped`, `delivered`, `cancelled` and `refunded` records remain valid. The original analytics definition remains paid/shipped/delivered. A pending or merely confirmed order does not count as a completed purchase. The storefront uses demonstration cash on delivery and does not integrate a payment provider.

## Recommendation behavior

The batch pipeline still performs customer-based cosine similarity. The API reads the saved recommendations, excludes completed purchases again, and removes hidden/out-of-stock products. It fills remaining places with popular available products, then catalog products when there is no sales history. The public reason does not disclose the other customer's code from the internal analytical output.

A card records an impression after at least half the card becomes visible. Clicks reference a real impression belonging to the same customer and product. Each impression can count at most one click. CTR is recorded clicks / recorded impressions. Purchase events count order lines when orders are placed; this is not the same as paid revenue or attribution to a particular recommendation. The analytics endpoint states this distinction.

## Cache and browser storage

TanStack Query caches GET data for one minute and retries only network/server errors, at most twice. Mutations are never automatically retried. Cart and order mutations invalidate their dependent queries; login/logout clears the query cache. Refresh cookies are never read by JavaScript. Only the compact-card preference goes into localStorage. The order retry key lives in a ref for the active checkout page; it is not a durable offline order queue.

Nginx caches Vite's content-hashed assets for a year and revalidates the HTML entry point. API responses are `no-store`. There is no service worker, IndexedDB store or offline checkout: the roadmap makes those conditional on a demonstrated need. A stale offline checkout would create misleading stock and authentication behavior.

## Source references

- [FastAPI JWT and password hashing](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/)
- [Alembic migration tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
- [TanStack Query documentation](https://tanstack.com/query/latest/docs/framework/react/overview)
