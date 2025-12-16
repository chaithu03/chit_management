# ChitFund API Usage Examples

Base URL: `http://127.0.0.1:8000`

## Table of Contents
1. [Dev/Seed Endpoints](#devseed-endpoints)
2. [Template Management](#template-management)
3. [Chit Management](#chit-management)
4. [Member Management](#member-management)
5. [Payment Management](#payment-management)
6. [Payout Management](#payout-management)
7. [Notification Management](#notification-management)

---

## Dev/Seed Endpoints

### 1. Create Organizer (Seed)
**POST** `/seed-organizer`

**cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/seed-organizer?name=John%20Organizer&phone_number=9876543210&email=john@example.com"
```

**Python:**
```python
import requests

response = requests.post(
    "http://127.0.0.1:8000/seed-organizer",
    params={
        "name": "John Organizer",
        "phone_number": "9876543210",
        "email": "john@example.com"
    }
)
print(response.json())
```

**Response:**
```json
{
  "organizer": {
    "id": 1,
    "name": "John Organizer",
    "phone_number": "9876543210",
    "email": "john@example.com",
    "role": "organizer",
    "created_at": "2025-12-10T04:20:26.987746"
  }
}
```

---

### 2. Seed Template (Dev)
**POST** `/organizer/{organizer_id}/seed-template-dev`

**cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/organizer/1/seed-template-dev"
```

**Python:**
```python
import requests

response = requests.post("http://127.0.0.1:8000/organizer/1/seed-template-dev")
print(response.json())
```

---

## Template Management

### 3. Create Template
**POST** `/organizer/{organizer_id}/templates`

**cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/organizer/1/templates" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "20 Month Chit Template",
    "total_months": 20,
    "total_amount": 1935000,
    "monthly_contribution": 5000,
    "items": [
      {"month_index": 1, "payout_amount": 80000},
      {"month_index": 2, "payout_amount": 81500},
      {"month_index": 3, "payout_amount": 83000},
      {"month_index": 4, "payout_amount": 84500},
      {"month_index": 5, "payout_amount": 86000},
      {"month_index": 6, "payout_amount": 87500},
      {"month_index": 7, "payout_amount": 89000},
      {"month_index": 8, "payout_amount": 90500},
      {"month_index": 9, "payout_amount": 92000},
      {"month_index": 10, "payout_amount": 93500},
      {"month_index": 11, "payout_amount": 95000},
      {"month_index": 12, "payout_amount": 96500},
      {"month_index": 13, "payout_amount": 99000},
      {"month_index": 14, "payout_amount": 102000},
      {"month_index": 15, "payout_amount": 105000},
      {"month_index": 16, "payout_amount": 108000},
      {"month_index": 17, "payout_amount": 111000},
      {"month_index": 18, "payout_amount": 114000},
      {"month_index": 19, "payout_amount": 117000},
      {"month_index": 20, "payout_amount": 120000}
    ]
  }'
```

**Python:**
```python
import requests

payload = {
    "name": "20 Month Chit Template",
    "total_months": 20,
    "total_amount": 1935000,
    "items": [
        {"month_index": 1, "payout_amount": 80000},
        {"month_index": 2, "payout_amount": 81500},
        {"month_index": 3, "payout_amount": 83000},
        {"month_index": 4, "payout_amount": 84500},
        {"month_index": 5, "payout_amount": 86000},
        {"month_index": 6, "payout_amount": 87500},
        {"month_index": 7, "payout_amount": 89000},
        {"month_index": 8, "payout_amount": 90500},
        {"month_index": 9, "payout_amount": 92000},
        {"month_index": 10, "payout_amount": 93500},
        {"month_index": 11, "payout_amount": 95000},
        {"month_index": 12, "payout_amount": 96500},
        {"month_index": 13, "payout_amount": 99000},
        {"month_index": 14, "payout_amount": 102000},
        {"month_index": 15, "payout_amount": 105000},
        {"month_index": 16, "payout_amount": 108000},
        {"month_index": 17, "payout_amount": 111000},
        {"month_index": 18, "payout_amount": 114000},
        {"month_index": 19, "payout_amount": 117000},
        {"month_index": 20, "payout_amount": 120000}
    ]
}

response = requests.post(
    "http://127.0.0.1:8000/organizer/1/templates",
    json=payload
)
print(response.json())
```

---

### 4. List Templates
**GET** `/organizer/{organizer_id}/templates`

**cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/organizer/1/templates"
```

**Python:**
```python
import requests

response = requests.get("http://127.0.0.1:8000/organizer/1/templates")
print(response.json())
```

---

### 5. Get Template Details
**GET** `/organizer/{organizer_id}/templates/{template_id}`

**cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/organizer/1/templates/1"
```

**Python:**
```python
import requests

response = requests.get("http://127.0.0.1:8000/organizer/1/templates/1")
print(response.json())
```

---

### 6. Get Template Items
**GET** `/organizer/{organizer_id}/templates/{template_id}/items`

**cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/organizer/1/templates/1/items"
```

**Python:**
```python
import requests

response = requests.get("http://127.0.0.1:8000/organizer/1/templates/1/items")
print(response.json())
```

---

## Chit Management

### 7. Create Chit
**POST** `/organizer/{organizer_id}/chits`

**cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/organizer/1/chits" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "January 2025 Chit",
    "template_id": 1,
    "start_date": "2025-01-01"
  }'
```

**Python:**
```python
import requests
from datetime import date

payload = {
    "title": "January 2025 Chit",
    "template_id": 1,
    "start_date": "2025-01-01"
}

response = requests.post(
    "http://127.0.0.1:8000/organizer/1/chits",
    json=payload
)
print(response.json())
```

---

### 8. List Chits
**GET** `/organizer/{organizer_id}/chits`

**cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/organizer/1/chits"
```

**Python:**
```python
import requests

response = requests.get("http://127.0.0.1:8000/organizer/1/chits")
print(response.json())
```

---

### 9. Get Chit Details
**GET** `/organizer/{organizer_id}/chits/{chit_id}`

**cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/organizer/1/chits/1"
```

**Python:**
```python
import requests

response = requests.get("http://127.0.0.1:8000/organizer/1/chits/1")
print(response.json())
```

---

### 10. Get Chit Schedule
**GET** `/organizer/{organizer_id}/chits/{chit_id}/schedule`

**cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/organizer/1/chits/1/schedule"
```

**Python:**
```python
import requests

response = requests.get("http://127.0.0.1:8000/organizer/1/chits/1/schedule")
print(response.json())
```

---

## Member Management

### 11. Add Member to Chit
**POST** `/organizer/{organizer_id}/chits/{chit_id}/add-member`

**cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/organizer/1/chits/1/add-member" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Member",
    "phone_number": "9876543211",
    "email": "alice@example.com",
    "member_number": 1,
    "preferred_lift_month": 5
  }'
```

**Python:**
```python
import requests

payload = {
    "name": "Alice Member",
    "phone_number": "9876543211",
    "email": "alice@example.com",
    "member_number": 1,
    "preferred_lift_month": 5
}

response = requests.post(
    "http://127.0.0.1:8000/organizer/1/chits/1/add-member",
    json=payload
)
print(response.json())
```

---

### 12. List Chit Members
**GET** `/organizer/{organizer_id}/chits/{chit_id}/members`

**cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/organizer/1/chits/1/members"
```

**Python:**
```python
import requests

response = requests.get("http://127.0.0.1:8000/organizer/1/chits/1/members")
print(response.json())
```

---

## Payment Management

### 13. Record Payment
**POST** `/organizer/{organizer_id}/payments`

**cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/organizer/1/payments" \
  -H "Content-Type: application/json" \
  -d '{
    "chit_membership_id": 1,
    "month_index": 1,
    "paid_amount": 10000,
    "note": "Payment received via bank transfer",
    "recorded_by_user_id": 1
  }'
```

**Python:**
```python
import requests

payload = {
    "chit_membership_id": 1,
    "month_index": 1,
    "paid_amount": 10000,
    "note": "Payment received via bank transfer",
    "recorded_by_user_id": 1
}

response = requests.post(
    "http://127.0.0.1:8000/organizer/1/payments",
    json=payload
)
print(response.json())
```

---

### 14. List Chit Payments
**GET** `/organizer/{organizer_id}/chits/{chit_id}/payments`

**cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/organizer/1/chits/1/payments"
```

**Python:**
```python
import requests

response = requests.get("http://127.0.0.1:8000/organizer/1/chits/1/payments")
print(response.json())
```

---

## Payout Management

### 15. Assign Lift (Assign Payout)
**POST** `/organizer/{organizer_id}/chits/{chit_id}/assign-lift`

**cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/organizer/1/chits/1/assign-lift" \
  -H "Content-Type: application/json" \
  -d '{
    "month_index": 1,
    "member_user_id": 2,
    "payout_amount": 80000,
    "admin_note": "Member won the bid for month 1"
  }'
```

**Python:**
```python
import requests

payload = {
    "month_index": 1,
    "member_user_id": 2,
    "payout_amount": 80000,
    "admin_note": "Member won the bid for month 1"
}

response = requests.post(
    "http://127.0.0.1:8000/organizer/1/chits/1/assign-lift",
    json=payload
)
print(response.json())
```

---

### 16. List Chit Payouts
**GET** `/organizer/{organizer_id}/chits/{chit_id}/payouts`

**cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/organizer/1/chits/1/payouts"
```

**Python:**
```python
import requests

response = requests.get("http://127.0.0.1:8000/organizer/1/chits/1/payouts")
print(response.json())
```

---

## Notification Management

### 17. Get User Notifications
**GET** `/user/{user_id}/notifications`

**Get all notifications:**
```bash
curl -X GET "http://127.0.0.1:8000/user/2/notifications"
```

**Get only unread notifications:**
```bash
curl -X GET "http://127.0.0.1:8000/user/2/notifications?read=false"
```

**Get only read notifications:**
```bash
curl -X GET "http://127.0.0.1:8000/user/2/notifications?read=true"
```

**Python:**
```python
import requests

# Get all notifications
response = requests.get("http://127.0.0.1:8000/user/2/notifications")
print(response.json())

# Get only unread notifications
response = requests.get(
    "http://127.0.0.1:8000/user/2/notifications",
    params={"read": False}
)
print(response.json())
```

---

### 18. Mark Notification as Read
**PUT** `/user/{user_id}/notifications/{notification_id}/read`

**cURL:**
```bash
curl -X PUT "http://127.0.0.1:8000/user/2/notifications/1/read"
```

**Python:**
```python
import requests

response = requests.put("http://127.0.0.1:8000/user/2/notifications/1/read")
print(response.json())
```

---

## Complete Workflow Example

Here's a complete example of creating a chit fund from scratch:

```python
import requests
from datetime import date

BASE_URL = "http://127.0.0.1:8000"

# Step 1: Create an organizer
print("Step 1: Creating organizer...")
org_response = requests.post(
    f"{BASE_URL}/seed-organizer",
    params={
        "name": "John Organizer",
        "phone_number": "9876543210",
        "email": "john@example.com"
    }
)
organizer = org_response.json()["organizer"]
organizer_id = organizer["id"]
print(f"Organizer created with ID: {organizer_id}")

# Step 2: Create a template using seed endpoint
print("\nStep 2: Creating template...")
template_response = requests.post(
    f"{BASE_URL}/organizer/{organizer_id}/seed-template-dev"
)
template = template_response.json()["template"]
template_id = template["id"]
print(f"Template created with ID: {template_id}")

# Step 3: Create a chit
print("\nStep 3: Creating chit...")
chit_response = requests.post(
    f"{BASE_URL}/organizer/{organizer_id}/chits",
    json={
        "title": "January 2025 Chit",
        "template_id": template_id,
        "start_date": "2025-01-01"
    }
)
chit = chit_response.json()["chit"]
chit_id = chit["id"]
print(f"Chit created with ID: {chit_id}")

# Step 4: Add members
print("\nStep 4: Adding members...")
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
    member = member_response.json()["member"]
    print(f"Member {name} added with ID: {member['id']}")

# Step 5: Record a payment
print("\nStep 5: Recording payment...")
payment_response = requests.post(
    f"{BASE_URL}/organizer/{organizer_id}/payments",
    json={
        "chit_membership_id": 1,
        "month_index": 1,
        "paid_amount": 10000,
        "note": "First month payment"
    }
)
print("Payment recorded successfully")

# Step 6: Assign lift for month 1
print("\nStep 6: Assigning lift...")
lift_response = requests.post(
    f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}/assign-lift",
    json={
        "month_index": 1,
        "member_user_id": 2,  # Assuming Alice is user_id 2
        "payout_amount": 80000,
        "admin_note": "First month lift assigned"
    }
)
print("Lift assigned successfully")

# Step 7: Get chit details
print("\nStep 7: Getting chit details...")
chit_details = requests.get(
    f"{BASE_URL}/organizer/{organizer_id}/chits/{chit_id}"
)
print(chit_details.json())

# Step 8: Get notifications for member
print("\nStep 8: Getting notifications...")
notifications = requests.get(f"{BASE_URL}/user/2/notifications")
print(notifications.json())

print("\nWorkflow completed!")
```

---

## Notes

- Replace `organizer_id`, `chit_id`, `template_id`, `user_id`, etc. with actual IDs from your database
- All dates should be in `YYYY-MM-DD` format
- The API returns JSON responses
- Error responses will include a `detail` field with the error message
- Use the interactive docs at `http://127.0.0.1:8000/docs` for testing

## Scheme: per-member payments & monthly payouts

- **Per-member monthly payment:** ₹5,000 (fixed)  
- **Per-member total contribution (20 months):** ₹100,000  
- **Monthly payouts schedule (month → amount):**  
  1: 80,000; 2: 81,500; 3: 83,000; 4: 84,500; 5: 86,000;  
  6: 87,500; 7: 89,000; 8: 90,500; 9: 92,000; 10: 93,500;  
  11: 95,000; 12: 96,500; 13: 99,000; 14: 102,000; 15: 105,000;  
  16: 108,000; 17: 111,000; 18: 114,000; 19: 117,000; 20: 120,000  
- **Net for a member lifting in month _N_:** `payout(N) – 100,000`  
  Examples: Month 1 → –20,000; Month 10 → –6,500; Month 14 → +2,000; Month 20 → +20,000.

