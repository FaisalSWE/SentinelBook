import uuid
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_invalid_time_range_rejected():
    payload = {
        "user_id": 1,
        "resource_id": 1,
        "start_time": "2027-02-01T14:00:00",
        "end_time": "2027-02-01T12:00:00",  # Earlier than start_time
    }
    res = client.post("/bookings/", json=payload)
    assert res.status_code == 422


def test_double_booking_and_cancel_workflow():
    # Create owner user and resource for isolation
    unique_email = f"qa_{uuid.uuid4().hex[:8]}@sentinelbook.local"
    user_res = client.post("/users", json={
        "full_name": "QA Tester",
        "email": unique_email,
        "password": "password123",
    })
    assert user_res.status_code == 201
    user_id = user_res.json()["id"]

    # Create a second user to test ownership enforcement (403)
    other_email = f"other_{uuid.uuid4().hex[:8]}@sentinelbook.local"
    other_res = client.post("/users", json={
        "full_name": "Other User",
        "email": other_email,
        "password": "password123",
    })
    assert other_res.status_code == 201

    res_res = client.post("/resources", json={
        "name": f"QA Room {uuid.uuid4().hex[:4]}",
        "category": "QA",
        "capacity": 4,
    })
    assert res_res.status_code == 201
    resource_id = res_res.json()["id"]

    slot = {
        "user_id": user_id,
        "resource_id": resource_id,
        "start_time": "2027-06-15T09:00:00",
        "end_time": "2027-06-15T11:00:00",
    }

    # 1st booking succeeds
    b1 = client.post("/bookings/", json=slot)
    assert b1.status_code == 201
    booking_id = b1.json()["id"]

    # Overlapping booking fails with 409 Conflict
    b2 = client.post("/bookings/", json=slot)
    assert b2.status_code == 409

    # Unauthenticated cancel fails with 401
    unauth_cancel = client.patch(f"/bookings/{booking_id}/cancel")
    assert unauth_cancel.status_code == 401

    # Different user cannot cancel someone else's booking (403)
    other_login = client.post("/auth/login", json={
        "email": other_email,
        "password": "password123",
    })
    assert other_login.status_code == 200
    other_headers = {"Authorization": f"Bearer {other_login.json()['access_token']}"}
    forbidden_cancel = client.patch(f"/bookings/{booking_id}/cancel", headers=other_headers)
    assert forbidden_cancel.status_code == 403

    # Owner logs in and cancels booking (200)
    owner_login = client.post("/auth/login", json={
        "email": unique_email,
        "password": "password123",
    })
    assert owner_login.status_code == 200
    owner_headers = {"Authorization": f"Bearer {owner_login.json()['access_token']}"}
    cancel = client.patch(f"/bookings/{booking_id}/cancel", headers=owner_headers)
    assert cancel.status_code == 200
    assert cancel.json()["status"] == "cancelled"

    # Rebooking the cancelled slot now succeeds (201)
    b3 = client.post("/bookings/", json=slot)
    assert b3.status_code == 201