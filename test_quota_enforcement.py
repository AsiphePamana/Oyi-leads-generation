#!/usr/bin/env python3
"""
Test script for quota enforcement
"""
import requests
import json

base_url = "http://localhost:8000"

print("🧪 QUOTA ENFORCEMENT TESTS")
print("=" * 80)

# Login
print("\n1. LOGIN")
print("-" * 80)
login_response = requests.post(
    f"{base_url}/api/v1/auth/login",
    json={"email": "test@test.com", "password": "test123"}
)
token = login_response.json()['access_token']
print(f"✅ Logged in as test@test.com")

headers = {"Authorization": f"Bearer {token}"}

# Get quotas
print("\n2. GET QUOTAS (Org 8)")
print("-" * 80)
quotas_response = requests.get(
    f"{base_url}/api/v1/campaigns/quotas?organization_id=8",
    headers=headers
)
quotas = quotas_response.json()
print(f"Package: {quotas['package']['display_name']}")
print(f"Campaigns: {quotas['quotas']['campaigns']['current']}/{quotas['quotas']['campaigns']['limit']}")
print(f"Leads: {quotas['quotas']['leads']['current']}/{quotas['quotas']['leads']['limit']}")
print(f"Team Members: {quotas['quotas']['team_members']['current']}/{quotas['quotas']['team_members']['limit']}")

# Create campaigns until quota exceeded
print("\n3. CREATE CAMPAIGNS (Testing Quota)")
print("-" * 80)
for i in range(1, 4):
    campaign_data = {
        "name": f"Quota Test Campaign {i}",
        "organization_id": 8,
        "campaign_type": "one_time",
        "subject": "Test",
        "body": "Test body",
        "lead_filters": json.dumps({"status": "new"})
    }
    response = requests.post(
        f"{base_url}/api/v1/campaigns/",
        json=campaign_data,
        headers=headers
    )
    
    if response.status_code == 201:
        print(f"  Campaign {i}: ✅ CREATED")
    elif response.status_code == 403:
        detail = response.json()['detail']
        print(f"  Campaign {i}: ❌ BLOCKED - {detail['message']}")
        print(f"    Current: {detail['current']}, Limit: {detail['limit']}")
        break
    else:
        print(f"  Campaign {i}: ⚠️  Error {response.status_code}")

# Try to invite team member
print("\n4. INVITE TEAM MEMBER (Testing Quota)")
print("-" * 80)
invitation_data = {
    "email": "newmember@test.com",
    "organization_id": 8,
    "role": "member"
}
response = requests.post(
    f"{base_url}/api/v1/invitations/organization",
    json=invitation_data,
    headers=headers
)

if response.status_code == 403:
    detail = response.json()['detail']
    print(f"✅ BLOCKED - {detail['message']}")
    print(f"  Current: {detail['current']}, Limit: {detail['limit']}")
elif response.status_code == 201:
    print(f"⚠️  ALLOWED (should be blocked)")
else:
    print(f"⚠️  Error {response.status_code}: {response.text[:100]}")

# Try to create lead
print("\n5. CREATE LEAD (Testing Quota)")
print("-" * 80)
lead_data = {
    "first_name": "Test",
    "last_name": "Lead",
    "email": "testlead@test.com",
    "organization_id": 8
}
response = requests.post(
    f"{base_url}/api/v1/leads/",
    json=lead_data,
    headers=headers
)

if response.status_code == 201:
    print(f"✅ CREATED (within quota)")
elif response.status_code == 403:
    detail = response.json()['detail']
    print(f"❌ BLOCKED - {detail['message']}")
else:
    print(f"⚠️  Error {response.status_code}: {response.text[:100]}")

# Super admin test
print("\n6. SUPER ADMIN MONITORING")
print("-" * 80)
admin_login = requests.post(
    f"{base_url}/api/v1/auth/login",
    json={"email": "superadmin@sics.co.za", "password": "superadmin123"}
)
admin_token = admin_login.json()['access_token']
admin_headers = {"Authorization": f"Bearer {admin_token}"}

quotas_response = requests.get(
    f"{base_url}/api/v1/super-admin/quotas",
    headers=admin_headers
)

if quotas_response.status_code == 200:
    data = quotas_response.json()
    print(f"✅ Super admin can monitor quotas")
    print(f"  Organizations monitored: {len(data.get('quotas', []))}")
else:
    print(f"❌ Failed: {quotas_response.status_code}")

print("\n" + "=" * 80)
print("✅ TESTS COMPLETE")
print("=" * 80)
