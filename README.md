# SentinelBook

![SentinelBook CI](https://github.com/FaisalSWE/SentinelBook/actions/workflows/ci.yml/badge.svg)

A high-reliability booking and inventory REST API engineered with **FastAPI**, **MySQL 8.0**, and **SQLAlchemy**, backed by an automated **QA & concurrency testing suite** running in **GitHub Actions CI**.

---

## Key Engineering Highlights

- **Race-Condition Prevention:** Uses transactional row-level locking (`SELECT ... FOR UPDATE`) to eliminate double-bookings under concurrent load.
- **Database Optimization:** Normalized relational schema (`users`, `resources`, `bookings`) with foreign keys, `CHECK` constraints, and a covering composite index (`idx_bookings_resource_time`).
  - Verified via MySQL `EXPLAIN` on **10,000 seeded records**: `type: range`, **`186` rows scanned** (`>98%` reduction vs. full table scan), `Extra: Using where; Using index`.
- **Automated QA Suite:** `pytest` integration and multi-threaded concurrency tests achieving **90% code coverage**.
- **CI/CD Pipeline:** GitHub Actions automatically provisions MySQL 8.0, applies `docs/schema.sql`, and executes the full test suite on every push to `main`.

---

## Quick Start

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Initialize MySQL schema
# Run docs/schema.sql in MySQL Workbench or CLI

# 4. Configure environment
# Create .env with: DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@127.0.0.1:3306/sentinelbook_db

# 5. Seed 10,000 bookings & run tests
python seed_db.py
python -m pytest --cov=app --cov-report=term-missing

# 6. Start the API server
uvicorn app.main:app --reload
```

Interactive API docs (Swagger UI): `http://127.0.0.1:8000/docs`

---

## Documentation
- Database Schema: [`docs/schema.sql`](docs/schema.sql)
- QA Test Plan (ISTQB-Aligned): [`docs/TEST_PLAN.md`](docs/TEST_PLAN.md)