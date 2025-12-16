
import random
from fastapi.testclient import TestClient
from sqlmodel import SQLModel
from app.main import app, engine, get_organizer_overview

# Reset DB
SQLModel.metadata.drop_all(engine)
SQLModel.metadata.create_all(engine)

client = TestClient(app)

def setup_simulation():
    print("🚀 Starting Chit Fund Simulation...")

    # 1. Create Organizer
    print("\n[Step 1] Creating Organizer...")
    resp = client.post("/seed-organizer", params={"name": "Big Boss Organizer", "phone_number": "9999900000"})
    organizer = resp.json()["organizer"]
    org_id = organizer["id"]
    print(f"   -> Created Organizer: {organizer['name']} (ID: {org_id})")

    # 2. Create 3 Different Chit Templates
    print("\n[Step 2] Creating 3 Chit Templates...")
    templates = [
        {"name": "Standard 1L Chit", "total": 100000, "monthly": 5000},
        {"name": "Mini 20k Chit", "total": 20000, "monthly": 1000},
        {"name": "High Value 5L Chit", "total": 500000, "monthly": 25000},
    ]
    template_ids = []
    
    for t in templates:
        # Create payouts
        items = [{"month_index": i, "payout_amount": int(t["total"] * (0.8 + (0.01 * i)))} for i in range(1, 21)]
        # Adjust last item to match exact total if needed, but for logic we just override validation if we can,
        # but the API enforces sum. Let's make a valid distribution.
        # Actually simplest is flat payouts or valid sum. 
        # API requires sum(payouts) == total_amount CHECK models.py
        # Wait, the models says "sum of items... != total_amount" raises 400.
        # So I need exact math.
        # Let's simple create the item structure that sums up perfectly.
        # Simplest: Fixed dividend.
        
        # We will use the dev seed helper for standard structure if it matches, 
        # or just construct a valid one.
        # Constructing valid one:
        base = t["total"] // 20
        # If we want variable, we do base.
        # Let's valid items list that sums to total
        valid_items = [{"month_index": i, "payout_amount": base} for i in range(1, 21)]
        
        payload = {
            "name": t["name"],
            "total_months": 20,
            "total_amount": t["total"],
            "monthly_contribution": t["monthly"],
            "items": valid_items
        }
        resp = client.post(f"/organizer/{org_id}/templates", json=payload)
        if resp.status_code != 200:
            print(f"Error creating template {t['name']}: {resp.json()}")
            continue
        tm = resp.json()["template"]
        template_ids.append(tm["id"])
        print(f"   -> Created Template: {tm['name']} (Val: {tm['total_amount']})")

    # 3. Create 3 Chits
    print("\n[Step 3] Creating 3 Active Chits...")
    chit_ids = []
    for i, tid in enumerate(template_ids):
        payload = {
            "title": f"Chit Group {chr(65+i)}", # Group A, B, C
            "template_id": tid,
            "start_date": "2025-01-01"
        }
        resp = client.post(f"/organizer/{org_id}/chits", json=payload)
        chit = resp.json()["chit"]
        chit_ids.append(chit["id"])
        print(f"   -> Created Chit: {chit['title']} (ID: {chit['id']})")

    # 4. Create 40 Random Members and Assign Memberships
    print("\n[Step 4] Creating 40 Members and Assigning random memberships...")
    members = []
    for i in range(1, 41):
        # Create member logic is embedded in add-member, but we can't create standalone user yet via API easily 
        # without adding to a chit or using dev endpoint? 
        # Actually `add-member` creates usage.
        # But we want to mix them.
        # Strategy: Iterate chits, and randomly pick members from a virtual pool of 40 people.
        
        # Virtual pool
        members.append({
            "name": f"Member {i}",
            "phone": f"90000000{i:02d}",
            "email": f"m{i}@test.com"
        })

    # Distribute memberships
    # Rules: 
    # - Chit A (ID 1): 20 members (Pool 0-19)
    # - Chit B (ID 2): 20 members (Pool 10-29) -> Overlap with A (10-19)
    # - Chit C (ID 3): 20 members (Pool 20-39) -> Overlap with B (20-29)
    # This ensures:
    # - Members 0-9 are only in A
    # - Members 10-19 are in A & B
    # - Members 20-29 are in B & C
    # - Members 30-39 are only in C
    
    # Actually, Chit needs exactly fixed members? No, code doesn't strictly enforce max members yet 
    # but the logic implies full occupancy. Let's fill them up.
    
    allocations = {
        chit_ids[0]: members[0:20],
        chit_ids[1]: members[10:30],
        chit_ids[2]: members[20:40] 
    }

    # Add them via API
    for cid, member_list in allocations.items():
        print(f"   -> Populating Chit {cid} with {len(member_list)} members...")
        for idx, m in enumerate(member_list, start=1):
            payload = {
                "name": m["name"],
                "phone_number": m["phone"],
                "email": m["email"],
                "member_number": idx # Seat number in this chit
            }
            resp = client.post(f"/organizer/{org_id}/chits/{cid}/add-member", json=payload)
            if resp.status_code != 200:
                print(f"Failed to add {m['name']} to chit {cid}: {resp.json()}")

    # 5. Summary Reports
    print("\n[Step 5] Simulation Summary")
    
    # Organizer Report
    rep = client.get(f"/organizer/{org_id}/reports/overview").json()
    print(f"   -> Organizer Overview: {rep}")
    
    # Check a Multi-Chit Member (e.g., Member 15, phone 9000000015)
    # First we need their user_id. We can find it by inspecting the loop or just login via phone if we had that endpoint.
    # We can get it from the last add-member response or query list members.
    
    # Get members of Chit B to find Member 15's ID
    m_list = client.get(f"/organizer/{org_id}/chits/{chit_ids[1]}/members").json()["members"]
    # Look for Member 15
    target_user = next((x["user"] for x in m_list if x["user"]["name"] == "Member 15"), None)
    
    if target_user:
        uid = target_user["id"]
        print(f"\n   -> Inspecting 'Member 15' (User ID: {uid}) who should be in multiple chits:")
        user_chits = client.get(f"/member/{uid}/chits").json()
        print(f"      Member 15 is in {user_chits['count']} chits:")
        for c in user_chits["chits"]:
            print(f"      - {c['chit']['title']} (Contribution: {c['chit']['monthly_contribution']})")
            
    print("\n✅ Simulation Complete!")

if __name__ == "__main__":
    setup_simulation()
