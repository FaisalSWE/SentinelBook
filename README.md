# SentinelBook

![SentinelBook CI](https://github.com/FaisalSWE/SentinelBook/actions/workflows/ci.yml/badge.svg)

A booking and inventory REST API built with **FastAPI**, **MySQL 8.0**, and **SQLAlchemy**, backed by **Argon2/JWT security**, **Alembic migrations**, **Docker Compose**, and an automated **QA & concurrency testing suite** running in **GitHub Actions CI**.

---

## Key Engineering Highlights

- **Concurrency Safety:** Transactional row-level locking (`SELECT ... FOR UPDATE` on the parent `Resource` row *before* any plain `SELECT` to prevent stale MySQL `REPEATABLE READ` snapshots). Verified across **20 consecutive runs** of a 10-thread concurrency test (1× `201`, 9× `409`).
- **Authentication & Authorization:** **Argon2** salted password hashing (`argon2-cffi`), **JWT** bearer authentication (`POST /auth/login`), and owner/admin enforcement on booking cancellations (`401` unauthenticated, `403` non-owner).
- **Database Optimization & Migrations:** Normalized relational schema (`users`, `resources`, `bookings`) with foreign keys, `CHECK` constraints, **Alembic** migrations wired to SQLAlchemy models and `.env`, and a covering composite index (`idx_bookings_resource_time`).
  - *Query Performance Benchmark:* On a local MySQL 8.0 instance seeded with **10,000 bookings**, `EXPLAIN` reported `type: range`, **`186` rows examined**, and `Extra: Using where; Using index` (benchmark result; actual figures depend on dataset distribution and optimizer statistics).
- **Automated QA Suite:** `pytest` integration and multi-threaded concurrency tests achieving **~86% code coverage**.
- **CI/CD Pipeline:** GitHub Actions automatically provisions MySQL 8.0, applies `docs/schema.sql`, and executes the full test suite on every push to `main`.

---

## Quick Start (Docker)

```powershell
docker compose up --build
```

Interactive API docs (Swagger UI): `[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)`

---

## Quick Start (Local)

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
# Create .env with:
# DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@127.0.0.1:3306/sentinelbook_db
# JWT_SECRET_KEY=your-secret-key

# 4. Run database migrations
alembic upgrade head

# 5. Seed 10,000 bookings & run tests
python seed_db.py
python -m pytest --cov=app --cov-report=term-missing

# 6. Start the API server
uvicorn app.main:app --reload
```

Interactive API docs (Swagger UI): `[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)`

---

## Documentation
- Database Schema: [`docs/schema.sql`](docs/schema.sql)
- Migrations: [`alembic/`](alembic/)
- QA Test Plan (ISTQB-Aligned): [`docs/TEST_PLAN.md`](docs/TEST_PLAN.md)