"""
ChitFund API Test Script
Run this script to test all API endpoints with examples
"""

import requests
from datetime import date

BASE_URL = "http://127.0.0.1:8000"

def print_response(title, response):
    """Helper function to print formatted responses"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {response.json()}")
    except:
        print(f"Response: {response.text}")
    print()

# ============================================
# DEV/SEED ENDPOINTS
# ============================================

def test_seed_organizer():
    """Test: Create an organizer"""
    print_response(
        "1. Create Organizer",
        requests.post(
            f"{BASE_URL}/seed-organizer",
            params={
                "name": "John Organizer",
                "phone_number": "9876543210",
                "email": "john@example.com"
            }
        )
    )

def test_seed_template(organizer_id):
    """Test: Seed template"""
    print_response(
        "2. Seed Template",
        requests.post(f"{BASE_URL}/organizer/{organizer_id}/seed-template-dev")
    )

# ============================================
# TEMPLATE MANAGEMENT
# ============================================

def test_create_template(organizer_id):
    """Test: Create a custom template"""
    payload = {
        "name": "Custom 12 Month Template",
        "total_months": 12,
        "total_amount": 1200000,
        "items": [
            {"month_index": i, "payout_amount": 100000 + (i * 1000)}
            for i in range(1, 13)
        ]
    }
    print_response(
        "3. Create Template",
        requests.post(
            f"{BASE_URL}/organizer/{organizer_id}/templates",
            json=payload
        )
    )

def test_list_templates(organizer_id):
    """Test: List all templates"""
    print_response(
        "4. List Templates",
        requests.get(f"{BASE_URL}/organizer/{organizer_id}/templates")
    )

def test_get_template(organizer_id, template_id):
    """Test: Get template details"""
    print_response(
        "5. Get Template",
        requests.get(f"{BASE_URL}/organizer/{organizer_id}/templates/{template_id}")
    )

def test_get_template_items(organizer_id, template_id):
    """Test: Get template items"""
    print_response(
        "6. Get Template Items",
        requests.get(f"{BASE_URL}/organizer/{organizer_id}/templates/{template_id}/items")
    )

# ============================================
# CHIT MANAGEMENT
# ============================================

def test_create_chit(organizer_id, template_id):
    """Test: Create a chit"""
    payload = {
        "title": "January 2025 Chit",
        "template_id": template_id,
        "start_date": "2025-01-01"
    }
    print_response(
        "7. Create Chit",
        requests.post(
            f"{BASE_URL}/organizer/{organizer_id}/chits",
            json=payload
        )
    )

def test_list_chits(organizer_id):
    """Test: List all chits"""
    print_response(
        "8. List Chits",
        requests.get(f"{BASE_URL}/organizer/{organizer_id}/chits")
    )

def test_get_chit(organizer_id, chit_id):
    """Test: Get chit details"""
    print_response(
        "9. Get Chit",
        requests.get(f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}")
    )

def test_get_chit_schedule(organizer_id, chit_id):
    """Test: Get chit schedule"""
    print_response(
        "10. Get Chit Schedule",
        requests.get(f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}/schedule")
    )

# ============================================
# MEMBER MANAGEMENT
# ============================================

def test_add_member(organizer_id, chit_id):
    """Test: Add member to chit"""
    payload = {
        "name": "Alice Member",
        "phone_number": "9876543211",
        "email": "alice@example.com",
        "member_number": 1,
        "preferred_lift_month": 5
    }
    print_response(
        "11. Add Member",
        requests.post(
            f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}/add-member",
            json=payload
        )
    )

def test_list_members(organizer_id, chit_id):
    """Test: List chit members"""
    print_response(
        "12. List Members",
        requests.get(f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}/members")
    )

# ============================================
# PAYMENT MANAGEMENT
# ============================================

def test_record_payment(organizer_id, chit_membership_id):
    """Test: Record payment"""
    payload = {
        "chit_membership_id": chit_membership_id,
        "month_index": 1,
        "paid_amount": 10000,
        "note": "Payment received via bank transfer",
        "recorded_by_user_id": organizer_id
    }
    print_response(
        "13. Record Payment",
        requests.post(
            f"{BASE_URL}/organizer/{organizer_id}/payments",
            json=payload
        )
    )

def test_list_payments(organizer_id, chit_id):
    """Test: List chit payments"""
    print_response(
        "14. List Payments",
        requests.get(f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}/payments")
    )

# ============================================
# PAYOUT MANAGEMENT
# ============================================

def test_assign_lift(organizer_id, chit_id, member_user_id):
    """Test: Assign lift"""
    payload = {
        "month_index": 1,
        "member_user_id": member_user_id,
        "payout_amount": 80000,
        "admin_note": "Member won the bid for month 1"
    }
    print_response(
        "15. Assign Lift",
        requests.post(
            f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}/assign-lift",
            json=payload
        )
    )

def test_list_payouts(organizer_id, chit_id):
    """Test: List chit payouts"""
    print_response(
        "16. List Payouts",
        requests.get(f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}/payouts")
    )

# ============================================
# NOTIFICATION MANAGEMENT
# ============================================

def test_get_notifications(user_id, read=None):
    """Test: Get user notifications"""
    url = f"{BASE_URL}/user/{user_id}/notifications"
    if read is not None:
        url += f"?read={str(read).lower()}"
    print_response(
        f"17. Get Notifications (read={read})",
        requests.get(url)
    )

def test_mark_notification_read(user_id, notification_id):
    """Test: Mark notification as read"""
    print_response(
        "18. Mark Notification Read",
        requests.put(f"{BASE_URL}/user/{user_id}/notifications/{notification_id}/read")
    )

# ============================================
# MAIN TEST RUNNER
# ============================================

def run_complete_workflow():
    """Run a complete workflow example"""
    print("\n" + "="*60)
    print("RUNNING COMPLETE WORKFLOW TEST")
    print("="*60)
    
    # Step 1: Create organizer
    print("\n>>> Step 1: Creating organizer...")
    org_response = requests.post(
        f"{BASE_URL}/seed-organizer",
        params={
            "name": "Test Organizer",
            "phone_number": "9999999999",
            "email": "test@example.com"
        }
    )
    if org_response.status_code == 200:
        organizer_id = org_response.json()["organizer"]["id"]
        print(f"✓ Organizer created with ID: {organizer_id}")
    else:
        print(f"✗ Failed to create organizer: {org_response.text}")
        return
    
    # Step 2: Seed template
    print("\n>>> Step 2: Seeding template...")
    template_response = requests.post(
        f"{BASE_URL}/organizer/{organizer_id}/seed-template-dev"
    )
    if template_response.status_code == 200:
        template_id = template_response.json()["template"]["id"]
        print(f"✓ Template created with ID: {template_id}")
    else:
        print(f"✗ Failed to create template: {template_response.text}")
        return
    
    # Step 3: Create chit
    print("\n>>> Step 3: Creating chit...")
    chit_response = requests.post(
        f"{BASE_URL}/organizer/{organizer_id}/chits",
        json={
            "title": "Test Chit 2025",
            "template_id": template_id,
            "start_date": "2025-01-01"
        }
    )
    if chit_response.status_code == 200:
        chit_id = chit_response.json()["chit"]["id"]
        print(f"✓ Chit created with ID: {chit_id}")
    else:
        print(f"✗ Failed to create chit: {chit_response.text}")
        return
    
    # Step 4: Add members
    print("\n>>> Step 4: Adding members...")
    member_ids = []
    for i, name in enumerate(["Alice", "Bob", "Charlie"], start=1):
        member_response = requests.post(
            f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}/add-member",
            json={
                "name": f"{name} Member",
                "phone_number": f"987654321{i}",
                "email": f"{name.lower()}@example.com",
                "member_number": i,
                "preferred_lift_month": i * 5 if i * 5 <= 20 else None
            }
        )
        if member_response.status_code == 200:
            response_data = member_response.json()
            # Try to get user_id from member first, then from membership
            user_id = response_data.get("member", {}).get("id")
            if not user_id:
                user_id = response_data.get("membership", {}).get("user_id")
            membership_id = response_data.get("membership", {}).get("id")
            if user_id and membership_id:
                member_ids.append({"user_id": user_id, "membership_id": membership_id})
                print(f"✓ Member {name} added (user_id: {user_id}, membership_id: {membership_id})")
            else:
                print(f"✗ Failed to parse response for {name}: {response_data}")
        else:
            print(f"✗ Failed to add member {name}: {member_response.text}")
    
    if not member_ids:
        print("✗ No members added, cannot continue")
        return
    
    # Step 5: Record payment
    print("\n>>> Step 5: Recording payment...")
    payment_response = requests.post(
        f"{BASE_URL}/organizer/{organizer_id}/payments",
        json={
            "chit_membership_id": member_ids[0]["membership_id"],
            "month_index": 1,
            "paid_amount": 10000,
            "note": "First month payment"
        }
    )
    if payment_response.status_code == 200:
        print("✓ Payment recorded successfully")
    else:
        print(f"✗ Failed to record payment: {payment_response.text}")
    
    # Step 6: Assign lift
    print("\n>>> Step 6: Assigning lift...")
    lift_response = requests.post(
        f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}/assign-lift",
        json={
            "month_index": 1,
            "member_user_id": member_ids[0]["user_id"],
            "payout_amount": 80000,
            "admin_note": "First month lift assigned"
        }
    )
    if lift_response.status_code == 200:
        print("✓ Lift assigned successfully")
    else:
        print(f"✗ Failed to assign lift: {lift_response.text}")
    
    # Step 7: Get notifications
    print("\n>>> Step 7: Getting notifications...")
    notifications_response = requests.get(
        f"{BASE_URL}/user/{member_ids[0]['user_id']}/notifications"
    )
    if notifications_response.status_code == 200:
        notifs = notifications_response.json()["notifications"]
        print(f"✓ Found {len(notifs)} notifications")
        if notifs:
            print(f"  Latest: {notifs[0]['title']} - {notifs[0]['message']}")
    
    print("\n" + "="*60)
    print("WORKFLOW COMPLETED SUCCESSFULLY!")
    print("="*60)
    print(f"\nYou can now test individual endpoints with:")
    print(f"  - Organizer ID: {organizer_id}")
    print(f"  - Template ID: {template_id}")
    print(f"  - Chit ID: {chit_id}")
    print(f"  - Member User IDs: {[m['user_id'] for m in member_ids]}")
    print(f"  - Membership IDs: {[m['membership_id'] for m in member_ids]}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "workflow":
        # Run complete workflow
        run_complete_workflow()
    else:
        # Run individual tests (you need to provide IDs)
        print("To run individual tests, you need to provide IDs.")
        print("Example usage:")
        print("  python test_api.py workflow  # Run complete workflow")
        print("\nOr modify this script to use your own IDs:")
        print("  organizer_id = 1")
        print("  template_id = 1")
        print("  chit_id = 1")
        print("  # ... then call test functions")
        
        # Uncomment and modify these to test with your IDs:
        # organizer_id = 1
        # template_id = 1
        # chit_id = 1
        # test_list_chits(organizer_id)
        # test_get_chit(organizer_id, chit_id)

