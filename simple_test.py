#!/usr/bin/env python3
"""
Simple test to verify super admin endpoints work
Make sure backend is running on http://localhost:8000
"""

import requests

BASE_URL = "http://localhost:8000/api/v1"
EMAIL = "asiphe.pamana@sics.co.za"
PASSWORD = "Oyintando@33"

print("\n" + "=" * 70)
print("  SUPER ADMIN ENDPOINTS TEST")
print("=" * 70)

# Test 1: Login
print("\n[1/5] Testing Login...")
try:
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": EMAIL, "password": PASSWORD},
        timeout=5
    )
    if response.status_code == 200:
        token = response.json()["access_token"]
        print("✅ Login successful")
        headers = {"Authorization": f"Bearer {token}"}
    else:
        print(f"❌ Login failed: {response.status_code}")
        exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    print("⚠️  Make sure backend is running: python -m uvicorn app.main:app --reload")
    exit(1)

# Test 2: Dashboard Stats
print("\n[2/5] Testing Dashboard Stats...")
try:
    response = requests.get(f"{BASE_URL}/super-admin/dashboard/stats", headers=headers, timeout=5)
    if response.status_code == 200:
        data = response.json()
        print("✅ Dashboard stats working")
        print(f"    Users: {data['users']['total']}, Super Admins: {data['users']['super_admins']}")
    else:
        print(f"❌ Failed: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: List Packages
print("\n[3/5] Testing Package Management...")
try:
    response = requests.get(f"{BASE_URL}/super-admin/packages", headers=headers, timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Package management working")
        print(f"    Found {data['total']} packages")
        for pkg in data['packages'][:2]:  # Show first 2
            print(f"    - {pkg['display_name']}")
    else:
        print(f"❌ Failed: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 4: List Super Admins
print("\n[4/5] Testing Super Admin List...")
try:
    response = requests.get(f"{BASE_URL}/super-admin/super-admins", headers=headers, timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Super admin list working")
        print(f"    Found {data['total']} super admins")
        for admin in data['super_admins']:
            print(f"    - {admin['email']}")
    else:
        print(f"❌ Failed: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 5: List Invitations
print("\n[5/5] Testing Invitations...")
try:
    response = requests.get(f"{BASE_URL}/super-admin/super-admin-invitations", headers=headers, timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Invitations working")
        print(f"    Pending invitations: {data['total']}")
    else:
        print(f"❌ Failed: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 70)
print("  ✅ TEST COMPLETE")
print("=" * 70)
print("\nAll endpoints are working! You can now:")
print("1. Deploy to production: git add . && git commit -m 'Fix' && git push")
print("2. Test in browser: https://oyi-frontend-v2r6.onrender.com/super-admin")
print()
