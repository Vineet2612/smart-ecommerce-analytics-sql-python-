# Check the finished project, line by line

Use Windows PowerShell. Paste commands at the PS prompt without copying the prompt. SQL commands belong only at the mysql> prompt. Run one command at a time and resolve unexpected errors before continuing.

Your existing .env uses localhost:3306, database smart_ecommerce and user root. Its JWT key is already configured. You do not need to recreate it. Use Terminal A for setup/backend, Terminal B for frontend and Terminal C for checks. Demo orders add records and reduce stock; these commands are for a local/demo database.

## 1. Terminal A: open the project

```powershell
cd "C:\Users\vinee\OneDrive\Desktop\enhanced_sql_project"
.\.venv\Scripts\python.exe --version
node --version
npm.cmd --version
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
```

Expected: version numbers, then installed/already-satisfied dependencies. The existing .venv is already present; activation is unnecessary because commands name its Python directly. npm.cmd avoids npm.ps1 execution-policy errors.

## 2. Terminal A: check MySQL

```powershell
Test-NetConnection 127.0.0.1 -Port 3306
```

Expected: TcpTestSucceeded : True. If false, start the same MySQL server you used for the original project. To find an installed service:

```powershell
Get-Service *mysql*
```

If a stopped service appears, use an Administrator PowerShell to start its actual name, for example `Start-Service MySQL80` only if the name shown is MySQL80. If none appears, the server may have been started manually or through a manager; do not initialize over the old data directory.

Connect:

```powershell
& "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -h localhost -P 3306 -u root -p
```

Enter your existing MySQL password. It is invisible while typing. At the mysql> prompt, enter:

```sql
SHOW DATABASES;
CREATE DATABASE IF NOT EXISTS smart_ecommerce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

Expected: database list, successful create/no-change result, then return to PowerShell. CREATE DATABASE IF NOT EXISTS preserves an existing database.

## 3. Terminal A: back up and migrate

For the existing SQL database:

```powershell
New-Item -ItemType Directory -Force .\tmp | Out-Null
$backup = Join-Path (Get-Location) ("tmp\before_web_" + (Get-Date -Format 'yyyyMMdd_HHmmss') + ".sql")
& "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqldump.exe" -h localhost -P 3306 -u root -p --single-transaction --result-file=$backup smart_ecommerce
```

Enter the password. Success normally produces no text and creates a backup in tmp. If backup fails, resolve it before upgrading existing data.

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m backend.seed
```

Expected: migration success, `002 (head)`, and `Demo data ready. Existing data was preserved.` The migration may print little output. Seed inserts the original dataset only when the customer table is empty.

Do not run sql/setup.sql or sql/01_schema.sql to upgrade: the old classroom reset deletes/recreates tables.

If credentials need changing:

```powershell
notepad .env
```

Preserve the existing JWT_SECRET. Use your actual DB_PASSWORD, DB_HOST=localhost, DB_PORT=3306, DB_NAME=smart_ecommerce and DB_USER=root if those match your installation. CORS_ORIGINS should include `http://localhost:5173,http://127.0.0.1:5173`; COOKIE_SECURE=false for local HTTP. Leave DATABASE_URL unset for this MySQL path. Save; restart the backend after edits. Never paste .env passwords into chat.

## 4. Terminal A: check the original analytics

```powershell
.\.venv\Scripts\python.exe run_pipeline.py --as-of 2026-09-18
Get-ChildItem .\reports\*.csv
Get-Content .\reports\customer_segments.csv -TotalCount 6
Get-Content .\reports\recommendations.csv -TotalCount 6
.\questions.bat list
.\questions.bat 14
.\questions.bat all
.\demo.bat
```

Expected: five pipeline progress messages, two CSVs, sample rows, 16 question choices, C101 recommendations, all answers and the original demo. Counts vary with your data. The pipeline refreshes database result tables; the demo launcher retains its existing no-write behavior.

## 5. Terminal A: enable an admin demo (optional, once)

```powershell
$env:DEMO_PASSWORD = 'LocalAdmin123!'
.\.venv\Scripts\python.exe -m backend.seed --account aarav@example.com --role admin
Remove-Item Env:DEMO_PASSWORD
```

These are local demonstration credentials. Expected: demo data ready. If the account already exists, the command intentionally does not change its password or role; use credentials previously set. This is not a password-reset command.

## 6. Terminal A: start the backend

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

Expected: Uvicorn running on http://127.0.0.1:8000. The terminal stays busy because it is serving the app. Leave it open.

## 7. Terminal B: start the frontend

Open a second PowerShell window:

```powershell
cd "C:\Users\vinee\OneDrive\Desktop\enhanced_sql_project\frontend"
npm.cmd ci
npm.cmd run dev -- --port 5173 --strictPort
```

Expected: Vite displays http://127.0.0.1:5173/. Leave this terminal open. strictPort prevents silently switching to a port missing from CORS configuration.

## 8. Browser: try the finished storefront

Open http://127.0.0.1:5173/ . Expect DailyNest, green navigation, “Little things. Better days.” and product cards. Port 5173 is the website; 8000 is the API.

1. Click Sign in -> Create an account.
2. Enter first name Demo, last name Shopper, email demo.check@example.com, password DemoPass123!, city Delhi, state Delhi.
3. Create account. If the email exists, sign in instead or use a new example email.
4. Open The collection. Search Mouse. Filter Computers, minimum 500, maximum 2000, In stock, Price: low to high.
5. Expect Wireless Mouse at INR 1,200 in the unchanged original seed. Refresh: filters/search should survive in the URL.
6. Open the mouse, choose quantity 2 and Add to bag.
7. Open View bag. Expect two units and INR 2,400 if price is unchanged.
8. Change quantity to 1: expect INR 1,200. Refresh: cart contents persist.
9. Continue to checkout -> Place order. Expect “Your order is in.” and pending status. No real payment is collected.
10. Open Your orders and inspect the new order.
11. Open For you. Expect picks with WHY THIS PICK reasons. New users receive fallback picks. Click a recommendation to record a click.
12. Open Profile; verify name/email/location. Log out. Bag/orders should now lead to login. Sign in again: order history remains.
13. Resize the browser: mobile cards become two columns without horizontal scrolling.

Admin: log out, sign in as aarav@example.com / LocalAdmin123! if step 5 created it, then Profile -> Admin workspace. Inspect stock/orders/CTR. Progress the new pending order through confirmed -> shipped -> delivered. Sign in as the shopper again and check the new status. Normal customers cannot access admin actions.

Optional admin product: code DEMO-CUP-01, name Demo Coffee Cup, category Home & Kitchen, description A local demo product, price 250.00, cost 100.00, stock 5, Active checked. Save and search for it in the catalog. Use another code if it exists. Edit and uncheck Active afterwards to hide it from shoppers while retaining its admin record.

## 9. Terminal C: health and public API

Open a third PowerShell window:

```powershell
cd "C:\Users\vinee\OneDrive\Desktop\enhanced_sql_project"
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/ready
$base = 'http://127.0.0.1:8000/api/v1'
Invoke-RestMethod "$base/categories" | Format-Table
$list = Invoke-RestMethod "$base/products?q=Mouse&available=true&sort=price_asc&page=1&size=12"
$list.items | Format-Table product_id,product_name,unit_price,stock_quantity
```

Expected: status ok, status ready, categories and the mouse. Swagger: http://127.0.0.1:8000/docs -> GET /api/v1/products -> Try it out -> Execute -> HTTP 200 JSON.

## 10. Terminal C: API checkout and duplicate protection

Use the same Terminal C throughout because commands reuse variables. This creates a separate test shopper.

```powershell
$email = 'api-check-' + (Get-Date -Format 'yyyyMMddHHmmss') + '@example.com'
$body = @{email=$email; password='ApiCheck123!'; first_name='API'; last_name='Tester'; city='Delhi'; state='Delhi'} | ConvertTo-Json
$auth = Invoke-RestMethod "$base/auth/register" -Method Post -ContentType 'application/json' -Body $body -SessionVariable cookies
$headers = @{Authorization="Bearer $($auth.access_token)"}
$auth.user | Format-List
Invoke-RestMethod "$base/customers/me" -Headers $headers
$products = Invoke-RestMethod "$base/products?q=Mouse&available=true"
$pidToBuy = $products.items[0].product_id
$body = @{product_id=$pidToBuy; quantity=1} | ConvertTo-Json
$bag = Invoke-RestMethod "$base/cart/items" -Method Post -Headers $headers -ContentType 'application/json' -Body $body
$bag | ConvertTo-Json -Depth 5
$item = $bag.items[0].id
Invoke-RestMethod "$base/cart/items/$item" -Method Patch -Headers $headers -ContentType 'application/json' -Body '{"quantity":2}'
Invoke-RestMethod "$base/cart" -Headers $headers | ConvertTo-Json -Depth 5
Invoke-RestMethod "$base/cart/items/$item" -Method Delete -Headers $headers
Invoke-RestMethod "$base/cart/items" -Method Post -Headers $headers -ContentType 'application/json' -Body $body
```

Expected: profile, cart quantity 1 then 2, removal, then one unit added back.

```powershell
$orderHeaders = @{Authorization=$headers.Authorization; 'Idempotency-Key'=[guid]::NewGuid().ToString()}
$order = Invoke-RestMethod "$base/orders" -Method Post -Headers $orderHeaders
$order | ConvertTo-Json -Depth 6
$retry = Invoke-RestMethod "$base/orders" -Method Post -Headers $orderHeaders
$order.order_id -eq $retry.order_id
Invoke-RestMethod "$base/orders/$($order.order_id)" -Headers $headers | ConvertTo-Json -Depth 6
Invoke-RestMethod "$base/customers/me/orders" -Headers $headers | ConvertTo-Json -Depth 6
Invoke-RestMethod "$base/cart" -Headers $headers | ConvertTo-Json -Depth 5
Invoke-RestMethod "$base/customers/me/recommendations" -Headers $headers | Format-Table product_name,reason
```

Expected: pending order, True for matching order IDs, history, empty cart and readable recommendations. Replaying the same key must not create a second order.

Refresh/logout:

```powershell
$auth = Invoke-RestMethod "$base/auth/refresh" -Method Post -WebSession $cookies
$headers = @{Authorization="Bearer $($auth.access_token)"}
Invoke-RestMethod "$base/customers/me" -Headers $headers
Invoke-RestMethod "$base/auth/logout" -Method Post -WebSession $cookies
try { Invoke-RestMethod "$base/customers/me" -Headers $headers } catch { [int]$_.Exception.Response.StatusCode }
```

Expected: profile, logged-out message and 401 after revocation. More than ten auth requests per minute can produce 429; wait a minute before trying again.

## 11. Terminal C: expected rejection checks

```powershell
try { Invoke-RestMethod "$base/cart" } catch { [int]$_.Exception.Response.StatusCode }
try { Invoke-RestMethod "$base/products?size=100000" } catch { [int]$_.Exception.Response.StatusCode }
try { Invoke-RestMethod "$base/products/999999" } catch { [int]$_.Exception.Response.StatusCode }
```

Expected: 401, 422, 404. These are successful validation/security checks.

```powershell
$body = @{email=$email; password='ApiCheck123!'} | ConvertTo-Json
$auth = Invoke-RestMethod "$base/auth/login" -Method Post -ContentType 'application/json' -Body $body
$headers = @{Authorization="Bearer $($auth.access_token)"}
try { Invoke-RestMethod "$base/admin/orders" -Headers $headers } catch { [int]$_.Exception.Response.StatusCode }
try { Invoke-RestMethod "$base/cart/items" -Method Post -Headers $headers -ContentType 'application/json' -Body '{"product_id":2,"quantity":0}' } catch { [int]$_.Exception.Response.StatusCode }
```

Expected: 403 for admin access, 422 for invalid quantity. Automated tests cover cross-customer access, rollback and concurrency as well.

## 12. Terminal C: automated checks

From the project root:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check backend
.\.venv\Scripts\python.exe -m black --check backend
.\.venv\Scripts\python.exe -m mypy backend/app/schemas
.\.venv\Scripts\python.exe -m pip_audit
```

Last verified: 20 tests passed, lint/format/type checks passed and no known dependency vulnerabilities. Audit results can change as new advisories appear. pytest uses temporary test databases.

Optional real MySQL integration checks against your LOCAL DEMO data (mysql_check creates accounts/orders):

```powershell
.\.venv\Scripts\python.exe -m backend.mysql_check
.\.venv\Scripts\python.exe -m backend.profile
```

Expected: concurrent checkout/retry and recommendations passed, then timings and EXPLAIN. Timings vary and are not pass/fail thresholds.

Frontend checks:

```powershell
cd "C:\Users\vinee\OneDrive\Desktop\enhanced_sql_project\frontend"
npm.cmd run typecheck
npm.cmd run lint
npm.cmd test
npm.cmd run build
npm.cmd audit
npx.cmd playwright install chromium
npm.cmd run e2e
```

Expected: no type/lint errors, five component tests passed, dist build created and two end-to-end tests passed. Keep Terminal A running the backend. Playwright reuses/starts the frontend at 127.0.0.1:5173. Browser tests create shoppers/orders and reduce demo stock.

To watch the browser tests instead of running headless:

```powershell
npm.cmd run e2e -- --headed
```

This reruns the tests and adds more demo data. Do not run both suites simultaneously.

## 13. Optional Docker path

This is an alternative startup, not required for the manual path. Docker Desktop must be installed/running. Stop manual Terminal A/B servers with Ctrl+C first. Fill MYSQL_ROOT_PASSWORD, DB_PASSWORD and JWT_SECRET in .env; include http://localhost:8080 in CORS_ORIGINS.

```powershell
cd "C:\Users\vinee\OneDrive\Desktop\enhanced_sql_project"
docker --version
docker compose version
docker compose up --build -d
docker compose ps
docker compose exec backend python -m backend.seed
docker compose exec backend python -m ecommerce_analytics --as-of 2026-09-18
docker compose logs --tail=50 backend
docker compose logs --tail=50 frontend
```

Expected: backend/frontend/database healthy and migration job completed. Open http://localhost:8080 . Docker uses its own MySQL volume, separate from host MySQL. This path was prepared but not locally executed because Docker was unavailable.

```powershell
docker compose down
```

Stops Docker while preserving its database volume.

## 14. Stop and restart on future days

Ctrl+C in Terminal B, then Terminal A. Accounts/orders stay in MySQL. Next time, after MySQL is running, normally only these are needed:

Terminal A:

```powershell
cd "C:\Users\vinee\OneDrive\Desktop\enhanced_sql_project"
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

Terminal B:

```powershell
cd "C:\Users\vinee\OneDrive\Desktop\enhanced_sql_project\frontend"
npm.cmd run dev -- --port 5173 --strictPort
```

Open http://127.0.0.1:5173/ . Do not reinstall, seed or run every test on each visit. Rerun migrations when revisions are added and the analytics pipeline when you want fresh saved recommendations/segments.

## Troubleshooting

| Symptom | Check |
|---|---|
| MySQL connection refused | Server running and correct port 3306 |
| Access denied for root | Existing MySQL password matches .env |
| JWT_SECRET error | Preserve or generate a 32+ character random key and restart backend |
| Unknown web_accounts | Run migrations with the same configuration as backend |
| /health works but /ready fails | Database connection/migrations |
| Browser API failure | Terminal A still running on port 8000 |
| Origin is not allowed | Use configured port/origin 5173; restart API after changing .env |
| Port 5173 in use | Reuse existing frontend or stop it; do not start duplicate copies |
| Seeded email cannot register | Enable deliberately using backend.seed --account |
| 429 during auth checks | Rate limit working; wait a minute |
| No personalized pick for new user | Fallback is expected until completed purchases and pipeline refresh |
| Pending order absent from RFM | Original analytics counts paid/shipped/delivered, not pending/confirmed |


## Windows pytest temporary-folder permission error

If pytest reports WinError 5 for pytest-of-vinee or .pytest_cache, the failure is in temporary-folder setup, before the affected tests run. From the project root, use:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\test.ps1
```

The launcher creates unique temporary/cache paths for each run, so folders created under another Windows identity are not reused. It runs the same tests and forwards additional pytest arguments. The process-scoped execution policy does not change your saved Windows policy. Existing folders and database records are left untouched. Temporary outputs remain in the Windows Temp directory for inspection.


## Browser download repeatedly times out

If Chrome is already installed, skip the Playwright browser download. In the frontend PowerShell terminal, run:

```powershell
$env:PLAYWRIGHT_CHANNEL = "chrome"
npm.cmd run e2e
```

Keep the backend running on port 8000. This uses a separate automated Chrome session, not your normal personal browser profile. For installed Microsoft Edge, set the value to `msedge` instead. Use `npm.cmd run e2e -- --headed` to see the test browser. Remove the override with `Remove-Item Env:PLAYWRIGHT_CHANNEL` to return to the pinned Playwright browser used by CI.
