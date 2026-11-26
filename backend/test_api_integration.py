import sys
import os
sys.path.insert(0, os.path.abspath("."))
from fastapi.testclient import TestClient
from backend.app.main import app

def run_integration_tests():
    client = TestClient(app)
    print("--- 1. Testing Root & Health ---")
    res = client.get("/")
    assert res.status_code == 200, f"Root returned {res.status_code}"
    print("Root health check:", res.json())

    print("\n--- 2. Testing Facilities API ---")
    res = client.get("/api/facilities")
    assert res.status_code == 200
    facilities = res.json()
    assert len(facilities) >= 4, f"Expected at least 4 facilities, got {len(facilities)}"
    print(f"Loaded {len(facilities)} facilities: {[f['name'] for f in facilities]}")

    print("\n--- 3. Testing Auth Login ---")
    res = client.post("/api/auth/login", json={
        "email": "rahul.sharma@gmail.com",
        "password": "Customer@123"
    })
    assert res.status_code == 200, f"Login failed: {res.text}"
    auth_data = res.json()
    token = auth_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"Logged in user: {auth_data['user']['full_name']} (Role: {auth_data['user']['role']})")

    print("\n--- 4. Testing Slot & Facility Details ---")
    fac_id = facilities[0]["id"]
    res = client.get(f"/api/facilities/{fac_id}")
    assert res.status_code == 200
    fac_detail = res.json()
    slots = fac_detail.get("slots", [])
    print(f"Facility '{fac_detail['name']}' has {len(slots)} slots")
    avail_slot = next((s for s in slots if s["status"] == "available"), None)
    assert avail_slot is not None, "No available slot found to test booking"

    print("\n--- 5. Testing Concurrency Atomic Booking ---")
    res = client.post("/api/bookings", json={
        "facility_id": fac_id,
        "slot_id": avail_slot["id"],
        "vehicle_reg": "MH-02-CD-5678",
        "duration_hours": 2.0
    }, headers=headers)
    assert res.status_code == 200, f"Booking creation failed: {res.text}"
    booking = res.json()
    booking_code = booking["booking_code"]
    print(f"Created reservation: {booking_code} for Slot {booking['slot_number']} (Total: ₹{booking['total_amount']})")

    print("\n--- 6. Testing Simulated Payment Gateway ---")
    res = client.post("/api/payments/checkout", json={
        "reservation_id": booking["id"],
        "amount": booking["total_amount"],
        "payment_method": "UPI",
        "simulate_failure": False
    }, headers=headers)
    assert res.status_code == 200
    payment = res.json()
    print(f"Payment settled successfully: TXN ID {payment['transaction_id']}")

    print("\n--- 7. Testing Gate Entry Check-In ---")
    res = client.post("/api/sessions/check-in", json={
        "booking_code": booking_code,
        "vehicle_reg": "MH-02-CD-5678",
        "facility_id": fac_id,
        "gate": "Entry Gate 1"
    })
    assert res.status_code == 200, f"Gate check-in failed: {res.text}"
    session = res.json()
    print(f"Vehicle checked in! Session ID: {session['session_id']}, Bay: {session['slot_number']}")

    print("\n--- 8. Testing Gate Exit Check-Out & Fare Calculation ---")
    res = client.post("/api/sessions/check-out", json={
        "vehicle_reg": "MH-02-CD-5678",
        "facility_id": fac_id,
        "gate": "Exit Gate 1"
    })
    assert res.status_code == 200, f"Gate check-out failed: {res.text}"
    checkout = res.json()
    print(f"Vehicle checked out! Duration: {checkout['duration_minutes']} min, Charge: ₹{checkout['total_charge']}")

    print("\n--- 9. Testing OS Concurrency Lab Endpoints ---")
    # Mutex Race Demo
    res = client.post("/api/os-lab/race-demo/mutex")
    assert res.status_code == 200
    mutex_data = res.json()
    print(f"Mutex demo status: {mutex_data.get('status')} (Successes: {mutex_data.get('success_count')}, Collisions: {mutex_data.get('collisions')})")

    # Unsynchronized Race Demo (proves race condition bug)
    res = client.post("/api/os-lab/race-demo/unsynchronized")
    assert res.status_code == 200
    race_data = res.json()
    print(f"Unsynchronized race demo: {race_data.get('status')} (Collisions: {race_data.get('collisions')})")

    # Banker's algorithm state
    res = client.get("/api/os-lab/bankers/state")
    assert res.status_code == 200
    banker_data = res.json()
    print(f"Banker's Algorithm: is_safe={banker_data.get('is_safe')}, safe_sequence={banker_data.get('safe_sequence')}")

    # Deadlock RAG state
    res = client.get("/api/os-lab/deadlock/state")
    assert res.status_code == 200
    rag_data = res.json()
    print(f"Deadlock RAG status: {rag_data.get('status')} (Nodes: {len(rag_data.get('nodes', []))})")

    print("\n=======================================================")
    print("ALL 9 FULL-STACK INTEGRATION WORKFLOWS PASSED 100%!")
    print("=======================================================")

if __name__ == "__main__":
    run_integration_tests()
