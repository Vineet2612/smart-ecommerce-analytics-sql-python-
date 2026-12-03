# Using the REST API

Start the backend and open http://localhost:8000/docs. The schemas and descriptions are generated from the running application. `/openapi.json` is the machine-readable contract. Public product responses omit cost and customer responses omit hashes, refresh tokens and phone numbers.

All application endpoints begin with `/api/v1`. The browser calls this API, never MySQL.

| Method and path | Access | Purpose |
|---|---|---|
| POST /auth/register | Public, rate limited | Create customer account; rejects existing email |
| POST /auth/login | Public, rate limited | Sign in and set refresh cookie |
| POST /auth/refresh | Refresh cookie | Rotate refresh token and issue access JWT |
| POST /auth/logout | Refresh cookie | Revoke session and clear cookie |
| GET /products | Public | Server-side search, filters, sorting, pagination |
| GET /products/{id} | Public | Active product details |
| GET /categories | Public | Category choices |
| GET /customers/me | Customer | Current profile |
| GET /customers/me/orders | Customer | Paginated owned orders |
| GET /customers/me/recommendations | Customer | Up to eight explained picks |
| GET /cart | Customer | Current persistent cart and server total |
| POST /cart/items | Customer | Add product quantity |
| PATCH /cart/items/{id} | Owner | Replace cart-line quantity |
| DELETE /cart/items/{id} | Owner | Remove cart line |
| POST /orders | Customer | Transactional checkout with retry key |
| GET /orders/{id} | Owner | Order details |
| POST /events | Customer | View/impression/click tracking |
| GET /admin/products | Admin | Paginated catalog including inactive products |
| POST /admin/products | Admin | Create product |
| PUT /admin/products/{id} | Admin | Replace editable product fields |
| GET /admin/orders | Admin | Paginated order queue |
| PATCH /admin/orders/{id} | Admin | Validated status transition |
| GET /admin/analytics | Admin | Event counts and recommendation CTR |
| GET /health | Public | API process health |
| GET /ready | Public | Database and migrated account-table readiness |

## Example sequence

Use Swagger's request editors or PowerShell. The secret password below is an example, not a preinstalled account.

```powershell
$body = @{email='new@example.com'; password='ExamplePass123'; first_name='New'; last_name='Customer'; city='Delhi'; state='Delhi'} | ConvertTo-Json
$login = Invoke-RestMethod http://localhost:8000/api/v1/auth/register -Method Post -ContentType application/json -Body $body -SessionVariable session
$headers = @{Authorization="Bearer $($login.access_token)"}
Invoke-RestMethod 'http://localhost:8000/api/v1/products?q=Mouse&available=true&sort=price_asc&page=1&size=12'
$cart = @{product_id=2; quantity=1} | ConvertTo-Json
Invoke-RestMethod http://localhost:8000/api/v1/cart/items -Method Post -Headers $headers -ContentType application/json -Body $cart
$headers['Idempotency-Key'] = [guid]::NewGuid().ToString()
Invoke-RestMethod http://localhost:8000/api/v1/orders -Method Post -Headers $headers
# Retry exactly the same request/key after an uncertain network response.
Invoke-RestMethod http://localhost:8000/api/v1/auth/refresh -Method Post -WebSession $session
```

`product_id=2` is the original SQL demo's Wireless Mouse. Look up IDs when using another dataset.

A product page response looks like:

```json
{"items":[{"product_id":2,"product_code":"P002","product_name":"Wireless Mouse","category_id":1,"description":"Ergonomic wireless mouse","unit_price":"1200.00","stock_quantity":150,"is_active":true,"created_at":"2026-09-18T10:00:00"}],"total":1,"page":1,"size":12}
```

Money is serialized as a decimal string. Do not calculate authoritative order totals with browser floating-point arithmetic.

Supported product filters: `q`, `category`, `low`, `high`, `available`. Sort values: `newest`, `popularity`, `price_asc`, `price_desc`, `relevance`. Relevance puts an exact name match first, then stable product ID order; it is not a full-text search engine. Page sizes are limited to 48. Search `%` and `_` are escaped as literal text. SQL parameters are bound, not joined into SQL strings.

## Error contract

```json
{"error":{"message":"That quantity is not available.","details":null,"request_id":"request-uuid"}}
```

Validation details contain field paths and explanations, never echoed passwords. Statuses: 201 created, 200 successful read/update, 401 missing/expired credentials, 403 insufficient role/disallowed origin, 404 missing or unowned resource, 409 conflict/stock problem, 422 malformed request, 429 rate limit, 503 database not ready. Responses include `X-Request-ID`; use it to find the corresponding JSON log entry.

For admin product edits, submit `product_code`, `product_name`, `category_id`, `description`, `unit_price`, `unit_cost`, `stock_quantity`, `is_active`. Price must cover cost. Admins explicitly enter cost rather than receiving it from the public catalog response.

Status progression is pending -> confirmed -> shipped -> delivered. Pending/confirmed orders can be cancelled once and restore stock. Existing paid orders can progress to shipped. Refunds and reversals after shipment need a separate refund workflow and are not offered by this demo.
