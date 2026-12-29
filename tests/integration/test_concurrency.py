import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from fastapi.testclient import TestClient
from app.main import app


def test_concurrent_booking_prevents_double_booking():
    client = TestClient(app)

    # Create a fresh user and resource for isolation
    user_res = client.post("/users", json={
        "full_name": "Concurrency Tester",
        "email": f"race_{uuid.uuid4().hex[:8]}@sentinelbook.local",
        "password": "password123",
    })
    assert user_res.status_code == 201
    user_id = user_res.json()["id"]

    res_res = client.post("/resources", json={
        "name": f"Race Room {uuid.uuid4().hex[:4]}",
        "category": "Stress",
        "capacity": 1,
    })
    assert res_res.status_code == 201
    resource_id = res_res.json()["id"]

    payload = {
        "user_id": user_id,
        "resource_id": resource_id,
        "start_time": "2027-08-01T10:00:00",
        "end_time": "2027-08-01T12:00:00",
    }

    def attempt_booking():
        # Each thread creates its own request to hit the API simultaneously
        return TestClient(app).post("/bookings/", json=payload).status_code

    # Fire 10 simultaneous booking requests for the EXACT same slot
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(attempt_booking) for _ in range(10)]
        statuses = [f.result() for f in as_completed(futures)]

    # Exactly 1 MUST succeed (201), and the other 9 MUST be rejected (409)
    assert statuses.count(201) == 1, f"Expected 1 success, got statuses: {statuses}"
    assert statuses.count(409) == 9, f"Expected 9 conflicts, got statuses: {statuses}"