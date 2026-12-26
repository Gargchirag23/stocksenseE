# StockSense – Inventory & Supply Chain Analytics

**Type:** Academic project (DBMS Micro Project, B.Tech CSE 2nd year, BMS College of Engineering)
**Role:** Team of 4 – database design, SQL, backend and frontend
**Stack:** MySQL 8 · Python 3 · Flask · HTML / Jinja · Bootstrap 5 · Chart.js · SQLite (sql.js) for the online demo

**Live demo:** [stocksense-three-chi.vercel.app](https://stocksense-three-chi.vercel.app)
**Source code:** [github.com/Gargchirag23/stocksenseE](https://github.com/Gargchirag23/stocksenseE)

---

## One-line summary (for a portfolio card)
A full-stack inventory system for a socks and threads wholesaler: a normalized (BCNF) MySQL database with triggers, stored procedures and transactions, a Flask web app, and SQL analytics over 12 months of data.

## Short description (2–3 lines)
StockSense replaces a wholesaler's spreadsheet with a 12-table MySQL database in BCNF. Business rules are enforced inside the database by constraints, triggers and stored procedures, so a sale either completes in full or is rolled back. A Flask web app provides a dashboard, product CRUD, sales and purchase orders, and a reports page that runs 20 analysis queries and shows their SQL.

## Key features
- **Database design:** ER model (Chen and crow's-foot), normalized from an unnormalized register through 1NF, 2NF and 3NF to BCNF.
- **Integrity in the database:** PK/FK with ON DELETE rules, UNIQUE, 21 CHECK constraints (including a GSTIN format check), 6 indexes.
- **Triggers and transactions:** a BEFORE INSERT trigger blocks a sale when stock is short; the stored procedure wraps the order in a transaction and rolls the whole order back on error; an AFTER UPDATE trigger adds stock when a purchase order is received; every stock change is written to an audit log.
- **SQL analytics:** 20 queries covering joins (inner, left, self, multi-table), subqueries (IN, NOT IN, correlated, EXISTS, derived tables), GROUP BY/HAVING, a CTE and window functions (RANK, running total, LAG).
- **Web app:** 6 pages (dashboard with KPIs and charts, products, new sale, purchase orders, low stock, reports with "Show SQL"), all raw parameterized SQL with no ORM.
- **Online demo:** the same schema, triggers and queries running on SQLite in the browser; results match MySQL row for row on the seed data.

## Results from the data
- ₹21.83 lakh revenue at a 21.9% gross margin over 12 months (250 orders).
- December is the peak month (₹3.02 lakh); revenue falls 44% in February.
- One supplier delivers on time only 40% of the time (6.2 days late on average).
- ₹2.79 lakh (27% of stock value) is dead stock.
- The top 3 shops account for 47% of revenue.

## What I learned
- Turning an ER model into tables, and why each normal form removes a specific anomaly.
- Enforcing rules in the database (triggers, CHECK, foreign keys) rather than only in application code.
- Using transactions so a multi-step operation is atomic.
- Writing analytical SQL, including window functions, and turning results into business recommendations.

## Resume bullet points
- Designed a 12-table MySQL schema in BCNF for an inventory and supply chain system, with 21 CHECK constraints, foreign-key rules and 6 indexes.
- Implemented triggers and a transactional stored procedure that reject a sale when stock is short and roll back the whole order, plus an audit log of every stock movement.
- Built a Flask web app (6 pages, parameterized raw SQL) with a Chart.js dashboard and a reports page running 20 analytical queries (joins, subqueries, CTE, window functions).
- Analysed 12 months of order data to identify a peak month, an unreliable supplier and ₹2.79 lakh of dead stock.

## Screenshots
See `docs/screenshots/` and the diagrams in `docs/diagrams/`. A captioned demo video is at `docs/demo/StockSense_Demo.mp4`.
