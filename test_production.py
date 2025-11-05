#!/usr/bin/env python3
"""
Test production endpoints on Render
"""

import requests

PROD_URL = "https://oyi-backend-v2r6.onrender.com/api/v1"
EMAIL = "asiphe.pamana@sics.co.za"
PASSWORD = "Oyintando@33"

print("=" * 70)
print("  TESTING PRODUCTION ON RENDER")
print("=" * 70)

# Test 1: Login
print("\n[1/3] Testing Login...")
try:
    response = requests.post(
        f"{PROD_URL}/auth/login",
        json={"email": EMAIL, "password": PASSWORD},
        timeout=10
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✅ Login successful")
        headers = {"Authorization": f"Bearer {token}"}
    else:
        print(f"❌ Login failed")
        print(f"Response: {response.text}")
        exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# Test 2: Check if packages endpoint exists
print("\n[2/3] Testing Packages Endpoint...")
try:
    response = requests.get(
        f"{PROD_URL}/super-admin/packages",
        headers=headers,
        timeout=10
    )
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Packages endpoint working!")
        print(f"   Total packages: {data.get('total', 0)}")
        if data.get('packages'):
            for pkg in data['packages']:
                print(f"   - {pkg['display_name']}")
        else:
            print("   ⚠️  No packages found in database")
    elif response.status_code == 404:
        print(f"❌ Endpoint not found - Changes not deployed yet!")
        print(f"   Make sure you pushed to Git and Render redeployed")
    elif response.status_code == 401:
        print(f"❌ Authentication failed")
    else:
        print(f"❌ Failed with status {response.status_code}")
        print(f"Response: {response.text[:200]}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Check super admins endpoint
print("\n[3/3] Testing Super Admins Endpoint...")
try:
    response = requests.get(
        f"{PROD_URL}/super-admin/super-admins",
        headers=headers,
        timeout=10
    )
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Super admins endpoint working!")
        print(f"   Total: {data.get('total', 0)}")
        if data.get('super_admins'):
            for admin in data['super_admins']:
                print(f"   - {admin['email']}")
    elif response.status_code == 404:
        print(f"❌ Endpoint not found - Changes not deployed yet!")
    else:
        print(f"❌ Failed with status {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 70)
print("  DIAGNOSIS")
print("=" * 70)

print("\nIf you see 404 errors:")
print("1. Check if you pushed to Git: git push origin main")
print("2. Check Render dashboard: https://dashboard.render.com")
print("3. Wait for deployment to complete (shows 'Live' status)")
print("4. Check Render logs for errors")

print("\nIf you see 401 errors:")
print("1. Super admin might not be set up on production")
print("2. Run setup script on Render shell")

print("\nIf packages total is 0:")
print("1. Database doesn't have packages")
print("2. Run seed script on production")
print()
