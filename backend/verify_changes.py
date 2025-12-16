
import os
import requests
import json
import time

# Ensure we start with a fresh DB by removing the file if it exists, 
# but since the app creates it on startup, we might just rely on unique data or clear it via code.
# Ideally we should stop the server, delete db, start server. 
# For now, we assume the server is NOT running or we will restart it.
# Actually, I cannot restart the server here easily if I don't control the process.
# I will assume I can run the app using `fastapi run` or `uvicorn`.

# Let's write a script that imports 'app' and runs tests using TestClient to avoid server management issues.
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from app.main import app, engine, get_organizer_overview

# Re-create DB tables to ensure schema match
SQLModel.metadata.drop_all(engine)
SQLModel.metadata.create_all(engine)

client = TestClient(app)

def run_verification():
    print("Starting Verification...")

    # 1. Seed Organizer
    resp = client.post("/seed-organizer", params={"name": "Test Org", "phone_number": "1111111111"})
    print(f"Seed Organizer: {resp.status_code}")
    assert resp.status_code == 200
    organizer_id = resp.json()["organizer"]["id"]

    # 2. Create Template with Custom Monthly Contribution
    template_payload = {
        "name": "High Value Chit",
        "total_months": 20,
        "total_amount": 200000, # 10k * 20
        "monthly_contribution": 10000,
        "items": [{"month_index": i, "payout_amount": 10000} for i in range(1, 21)] # Dummy payout structure
    }
    resp = client.post(f"/organizer/{organizer_id}/templates", json=template_payload)
    print(f"Create Template: {resp.status_code}")
    if resp.status_code != 200:
        print(resp.json())
    assert resp.status_code == 200
    template_id = resp.json()["template"]["id"]
    print(f"Template Created. Monthly Contribution: {resp.json()['template']['monthly_contribution']}")
    assert resp.json()["template"]["monthly_contribution"] == 10000

    # 3. Create Chit
    chit_payload = {
        "title": "Rich Chit",
        "template_id": template_id,
        "start_date": "2025-01-01"
    }
    resp = client.post(f"/organizer/{organizer_id}/chits", json=chit_payload)
    print(f"Create Chit: {resp.status_code}")
    assert resp.status_code == 200
    chit_id = resp.json()["chit"]["id"]
    print(f"Chit Created. Monthly Contribution: {resp.json()['chit']['monthly_contribution']}")
    assert resp.json()["chit"]["monthly_contribution"] == 10000

    # 4. Add Member
    member_payload = {
        "name": "Rich Member",
        "phone_number": "2222222222",
        "email": "rich@example.com",
        "member_number": 1
    }
    resp = client.post(f"/organizer/{organizer_id}/chits/{chit_id}/add-member", json=member_payload)

    import json
    with open("debug.json", "w") as f:
        json.dump(resp.json(), f, indent=2)
    
    if resp.status_code != 200:
        print(resp.json())
    assert resp.status_code == 200
    
    resp_data = resp.json()
    if "id" not in resp_data["member"]:
        print("ID MISSING IN MEMBER!")
        # Fallback for debugging: try to use the seed organizer user
        # But we need the NEW member id.
        # Let's see what IS there.
        pass
    member_user_id = resp_data["member"]["id"]

    # 5. Verify Member Access
    resp = client.get(f"/member/{member_user_id}/chits")
    print(f"Member Chits: {resp.status_code}")
    assert resp.status_code == 200
    chits = resp.json()["chits"]
    print(f"Member has {len(chits)} chits")
    assert len(chits) == 1
    assert chits[0]["chit"]["id"] == chit_id

    # 6. Verify Reports
    resp = client.get(f"/organizer/{organizer_id}/reports/overview")
    print(f"Organizer Report: {resp.status_code}")
    print(resp.json())
    assert resp.status_code == 200
    assert resp.json()["total_chits"] == 1
    assert resp.json()["total_active_memberships"] == 1 

    print("\nSUCCESS: All verifications passed!")

if __name__ == "__main__":
    run_verification()
