# SentinelBook — Test Plan (ISTQB-Aligned)

## 1. Objective & Scope
Verify the functional correctness, data integrity, concurrency safety, and query performance of the **SentinelBook** Booking & Inventory API backed by MySQL 8.0.

**In Scope:**
- REST API endpoints (`/health`, `/health/db`, `/users`, `/resources`, `/bookings/`)
- Input validation (Pydantic boundary rules)
- Database constraints (`FOREIGN KEY`, `CHECK`, `UNIQUE`)
- Row-level locking against race conditions (`SELECT ... FOR UPDATE`)
- Composite index usage on 10,000+ booking records

## 2. Test Levels & Types
| Level / Type | Tool | Target | Status |
| :--- | :--- | :--- | :--- |
| Integration & API Functional | `pytest`, `TestClient` | CRUD, validation, overlap rejection, cancel/rebook | Passing (90% coverage) |
| Concurrency / Race-Condition | `pytest`, `ThreadPoolExecutor` | 10 simultaneous threads booking same slot → 1× `201`, 9× `409` | Passing |
| Database Performance | MySQL `EXPLAIN` | Composite index (`idx_bookings_resource_time`) on 10,000 rows | Verified (`186` rows scanned) |
| CI/CD Automated Regression | GitHub Actions (MySQL 8.0) | Full test suite on every push/PR to `main` | Active |

## 3. Test Cases Summary
| ID | Scenario | Expected Result | Result |
| :--- | :--- | :--- | :--- |
| TC-01 | `GET /health` | `200 OK`, `{"status": "ok"}` | Pass |
| TC-02 | `POST /bookings/` with `end_time <= start_time` | `422 Unprocessable Entity` | Pass |
| TC-03 | Overlapping booking on confirmed slot | `409 Conflict` | Pass |
| TC-04 | Cancel booking then rebook same slot | `200 OK` then `201 Created` | Pass |
| TC-05 | 10 concurrent bookings for identical slot | Exactly 1× `201`, 9× `409` | Pass |

## 4. Entry & Exit Criteria
- **Entry:** MySQL 8.0 service running and `docs/schema.sql` applied.
- **Exit:** 100% of automated tests pass with ≥ 85% code coverage in GitHub Actions CI.