# Beginner Walkthrough: How and Why This Project Works

For the complete original-plus-web-extension sequence, read [BUILD_FROM_START.md](BUILD_FROM_START.md). This document retains the earlier SQL/Python explanation.

This guide assumes you have never built a project before. Read it once from top to bottom, then keep it open while running the commands in the main README.

## 1. What are we building?

An online shop records raw facts: who the customers are, what products exist, and which items appear in each order. Raw facts alone do not answer business questions. This project turns those facts into:

- SQL reports for customers, products, categories, product pairs, and sales trends;
- RFM customer segments such as VIP and Inactive;
- personalized product recommendations with a human-readable reason;
- MySQL result tables that another application or dashboard can query.

The data travels in this direction:

```text
Seed data -> MySQL tables -> SQL views -> Python/Pandas
                                      -> RFM segments ---------+
                                      -> Recommendations ------+-> MySQL results + CSV files
```

## 2. Why this file was prepared first

`sql/01_schema.sql` was created first because the schema is the contract for the whole project. It decides names such as `customer_id`, data types, and which records may point to one another. Seed data cannot be written until the tables exist. SQL queries and Python cannot be written reliably until their input columns are known.

The build order is:

1. **Schema:** define the containers and rules.
2. **Seed data:** put realistic examples into those containers.
3. **Views and queries:** prove that the data model answers the business questions.
4. **Python:** consume the proven data and perform RFM/recommendation calculations.
5. **Tests:** check the calculation rules with tiny, predictable examples.
6. **Documentation:** explain the finished, verified system accurately.

## 3. Every folder and file

| Path | Why it exists |
|---|---|
| `sql/01_schema.sql` | Creates the database, tables, constraints, result tables, and indexes. |
| `sql/02_seed_data.sql` | Adds repeatable customers, products, orders, payments, reviews, and views for learning/demo use. |
| `sql/03_views.sql` | Creates reusable order, customer, and product calculations. |
| `sql/04_business_analysis.sql` | Contains the analytical sections behind the 16 business questions and shows advanced SQL. |
| `sql/05_transaction_example.sql` | Teaches how a transaction protects order and stock changes. |
| `sql/setup.sql` | Calls the first three SQL files in the required order. |
| `src/ecommerce_analytics/config.py` | Reads connection values safely from `.env`. |
| `src/ecommerce_analytics/database.py` | Contains every MySQL read and write made by Python. |
| `src/ecommerce_analytics/rfm.py` | Calculates recency, frequency, monetary value, scores, and segments. |
| `src/ecommerce_analytics/recommendations.py` | Calculates customer similarity and recommended products. |
| `src/ecommerce_analytics/pipeline.py` | Coordinates database reads, calculations, database writes, and CSV exports. |
| `src/ecommerce_analytics/__main__.py` | Makes `python -m ecommerce_analytics` work. |
| `run_pipeline.py` | Gives beginners an obvious script to run from the root folder. |
| `tests/` | Verifies important behavior without needing MySQL. |
| `reports/` | Receives generated CSV output; `.gitkeep` keeps the empty folder in Git. |
| `.env.example` | Shows required secrets/configuration without containing real secrets. |
| `.gitignore` | Stops passwords, virtual environments, caches, and generated reports entering Git. |
| `requirements.txt` | Simple dependency list for `pip install -r requirements.txt`. |
| `pyproject.toml` | Defines the installable Python package and test configuration. |
| `scripts/bootstrap_windows.ps1` | Automates Python environment setup on Windows. |

The project scope document summarizes the goals and implemented boundaries of this self-directed project.

## 4. How the database tables link together

A primary key uniquely identifies one row. For example, `customers.customer_id = 1` identifies one customer. A foreign key stores another table's primary key and creates the link.

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : appears_in
    CATEGORIES ||--o{ PRODUCTS : groups
    ORDERS ||--o{ PAYMENTS : receives
    CUSTOMERS ||--o{ REVIEWS : writes
    PRODUCTS ||--o{ REVIEWS : receives
    CUSTOMERS ||--o{ PRODUCT_VIEWS : creates
    PRODUCTS ||--o{ PRODUCT_VIEWS : is_viewed
    CUSTOMERS ||--o| CUSTOMER_SEGMENTS : receives
    CUSTOMERS ||--o{ RECOMMENDATIONS : receives
    PRODUCTS ||--o{ RECOMMENDATIONS : is_recommended
```

Example: to learn what Aarav bought, start at Aarav's `customer_id`, find matching rows in `orders`, find matching `order_items` using `order_id`, and finally find product names using `product_id`.

`order_items` is essential because one order can contain many products and one product can appear in many orders. It resolves this many-to-many relationship and also remembers the quantity and price at purchase time. We store that historical `unit_price` because the current product price may change later.

## 5. Why the database rules exist

- `PRIMARY KEY`: no two records have the same identity.
- `FOREIGN KEY`: an order cannot refer to a customer who does not exist.
- `NOT NULL`: required business facts cannot be forgotten.
- `UNIQUE`: customer codes, emails, order numbers, and product codes cannot repeat.
- `CHECK`: prevents impossible values such as a negative price or rating 8/5.
- `DEFAULT`: supplies a sensible value, such as the current time or pending status.
- `DECIMAL`: stores money exactly; floating-point types can introduce rounding surprises.
- `UNSIGNED`: IDs, quantities, and stock cannot be negative.
- `ENUM`: limits statuses to recognized values.

Foreign-key deletion behavior is deliberate. An order is business history, so deleting its customer is restricted. Deleting an order removes its line items with `CASCADE` because those lines have no meaning without the order.

## 6. Why views and indexes exist

`v_order_totals` calculates each valid order total once. Cancelled/refunded orders are excluded from revenue. `v_customer_metrics` builds on it, and `v_product_performance` provides units, revenue, and gross profit. A view is a saved query, not a duplicated copy of the data.

An index is similar to a book index: MySQL can locate a matching customer/date/product without scanning every row. Each project index supports a real join or filter. Indexes are not added to every column because they use disk space and make inserts slightly slower.

## 7. Advanced SQL, in plain language

- `JOIN` follows required relationships, such as an order to its items.
- `LEFT JOIN` keeps customers/products even when no matching purchase exists.
- `SELF JOIN` joins `order_items` to itself to discover two products in the same order.
- `GROUP BY` makes one answer per customer, product, or category.
- `HAVING` filters after grouping, unlike `WHERE`, which filters input rows.
- A subquery supplies another query's result, such as the average-spend threshold.
- A CTE (`WITH ...`) names a temporary intermediate result and makes multi-step questions readable.
- `CASE` converts numeric facts into labels such as One-time or Repeat.
- `ROW_NUMBER()` ranks categories separately for every customer.
- A transaction groups changes into one all-or-nothing unit.

### How each business query is solved

1. **Top 10 customers:** read the customer metrics view, sort by spend and then order count, and keep ten. Sorting by a second measure gives stable, sensible handling of equal spend.
2. **Not purchased recently:** keep the view's `NULL` last-order value for never-buyers and compare everyone else's date with a 90-day boundary.
3. **Repeat customers:** a `CASE` labels zero, one, and more-than-one orders as Prospect, One-time, and Repeat.
4. **Average lifetime value:** average `total_spent` only across customers with an order. Including prospects as zero would answer a different question and lower the value misleadingly.
5. **At-risk customers:** choose customers whose last order is between 60 and 90 days old. They are drifting away but have not crossed the inactive rule yet.
6. **Best-selling/most profitable:** the product view calculates units, revenue, and gross profit. Profit uses sale price minus unit cost and item discount. A production system would store historical cost on each item too.
7. **Best category:** group product performance by category and rank category revenue. `HAVING` removes categories with no revenue after aggregation.
8. **Bought together:** self-join two order lines from the same order. Product A's ID must be lower than B's, preventing reversed duplicates and preventing a product pairing with itself.
9. **Losing sales:** aggregate units by month, discover the latest month present in the data, compare it with the preceding month, and keep negative changes. Using the data's latest month makes the demo reproducible.
10. **Recommend to C101:** the Python pipeline writes ranked rows; SQL joins their numeric IDs back to readable customer/product names.
11. **Why recommended:** Python stores a plain-language contributing-customer explanation in the same recommendation row, so the reason is queryable and auditable.
12. **Interested customers:** group recommendations by product and count distinct recommended customers; average score helps order products with equal audience size.

Two supporting questions are included too. Favorite category uses `ROW_NUMBER()` separately inside each customer's category totals. High-value customers compare spend and frequency with purchasing-customer averages. The view-conversion query divides purchases by views and highlights products with enough browsing activity to evaluate.

## 8. Every Python function and why it exists

### `config.py`

- `DbConfig.from_env()` loads `.env`, supplies safe defaults for host/port/database, and raises a useful error if the username is missing.
- `DbConfig.db_url()` creates an encoded connection URL. This is safer than joining strings because passwords can contain special characters.

### `database.py`

- `get_engine()` makes SQLAlchemy's reusable connection pool and checks stale connections before using them.
- `load_customers()` loads all active customers. A left-side customer list is required so non-buyers do not disappear from RFM.
- `load_orders()` reads the trusted order-total view rather than recalculating revenue differently in Python.
- `load_purchases()` creates one customer/product quantity row for recommendation input and excludes cancelled/refunded orders.
- `save_results()` deletes old calculated output and inserts fresh output inside `engine.begin()`. If either insert fails, SQLAlchemy rolls back everything, so segments and recommendations never represent different runs.

### `rfm.py`

- `_score_quartiles()` ranks a measure into four relative groups. High frequency and monetary value are good; low recency is good, so recency scoring is reversed.
- `segment_customers()` groups orders per customer, calculates days since the last order, counts distinct orders, sums spend, scores R/F/M, and applies clear segment rules. A never-buyer uses days since joining as the available inactivity signal.

The segment rule order matters. Inactive is checked first so an old high spender is correctly marked Inactive rather than VIP. VIP requires strong scores in all three dimensions. Regular needs at least two purchases and a solid total score. Everyone else is Occasional.

### `recommendations.py`

- `recommend_products()` makes the customer-product matrix and the recommendations.
  1. A pivot table puts one customer on each row and one product in each column.
  2. Quantities become 1/0: bought or not bought.
  3. Cosine similarity computes purchase-pattern overlap, adjusted for basket size.
  4. Each candidate score is the sum of similar-customer weights.
  5. Already-owned products are set to zero.
  6. Remaining products are sorted; a contributing similar customer is named in the reason.

Cosine similarity for customers A and B is:

```text
similarity = shared-product dot product / (length of A vector * length of B vector)
```

This is collaborative filtering: the recommendation comes from collective behavior, not from manually assigning product categories. A new customer with no purchase history gets no collaborative recommendation; product popularity or browsing-based fallback would be the normal next feature.

### `pipeline.py`

- `run_analytics()` is the conductor. It connects, loads data, calls both algorithms, optionally writes MySQL results, and always exports CSV files.
- `make_parser()` defines `--as-of`, `--top-n`, and `--no-write` so behavior can change without editing code.
- `main()` handles command-line input and displays a short failure message while preserving the original exception as its cause.

## 9. How Python files connect

Imports make one Python file use another:

```text
run_pipeline.py
    imports pipeline.main
        imports database functions
imports config.DbConfig
imports rfm.segment_customers
imports recommendations.recommend_products
```

The `src/ecommerce_analytics/__init__.py` file marks a package. The `pyproject.toml` setting `package-dir = {"" = "src"}` tells the installer where that package lives. Installing with `pip install -e .` adds it to the environment in editable mode, so changes are used immediately.

## 10. What happens during one run

1. `.env` gives Python the connection settings.
2. SQLAlchemy/PyMySQL connects to MySQL.
3. Pandas reads customers, completed order totals, and purchases.
4. RFM returns one segment per active customer.
5. Collaborative filtering returns up to five unowned products per purchasing customer.
6. One database transaction refreshes `customer_segments` and `recommendations`.
7. Pandas writes the same results to CSV for easy inspection.
8. `04_business_analysis.sql` can now answer recommendation questions 10-12 as well as the original SQL questions.

## 11. How to approach and debug problems

Work from the bottom of the dependency chain:

1. **Can MySQL connect?** Run `mysql -u root -p`.
2. **Does the database exist?** Run `SHOW DATABASES;`.
3. **Are rows present?** Run `USE smart_ecommerce; SELECT COUNT(*) FROM orders;`.
4. **Do views work?** Run `SELECT * FROM v_order_totals LIMIT 5;`.
5. **Does Python import?** Run `python -c "import ecommerce_analytics"` inside the virtual environment.
6. **Do calculations work alone?** Run `pytest` (it does not require MySQL).
7. **Does integration work without writing?** Run the pipeline with `--no-write`.
8. **Does the full pipeline work?** Run without `--no-write`, then query the result tables.

Read the last line of an error first. “Access denied” means credentials/permissions, “Unknown database” means SQL setup was not run, and “Can't connect” usually means the MySQL service is stopped or the host/port is wrong.

## 12. Safe ways to extend it

- Add product popularity as a cold-start recommendation for new customers.
- Weight recent purchases more strongly than old ones.
- Use product views as a weaker preference signal.
- Schedule the pipeline daily.
- Add a dashboard connected to the views/result tables.
- Evaluate recommendations with precision@K on held-out purchases.

Change one layer at a time. If you add a database column, update the schema, seed data, SQL read query, Python transformation, database write columns, tests, and documentation—in that order.
