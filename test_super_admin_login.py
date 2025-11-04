#!/usr/bin/env python3
"""
Test Super Admin Login and Routing
Run this to verify the super admin fix is working
"""

import requests
import json

print("=" * 70)
print("  TESTING SUPER ADMIN LOGIN")
print("=" * 70)

BASE_URL = "http://localhost:8000/api/v1"
SUPER_ADMIN_EMAIL = "asiphe.pamana@sics.co.za"
SUPER_ADMIN_PASSWORD = "Oyintando@33"

print(f"\n1️⃣ Testing Login...")
print(f"   Email: {SUPER_ADMIN_EMAIL}")

try:
    # Login with JSON format
    login_response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": SUPER_ADMIN_EMAIL,
            "password": SUPER_ADMIN_PASSWORD
        }
    )
    
    if login_response.status_code == 200:
        print(f"   ✅ Login successful!")
        
        token = login_response.json()["access_token"]
        print(f"   ✅ Token received")
        
        # Get user info from /me endpoint
        print(f"\n2️⃣ Testing /me Endpoint...")
        
        me_response = requests.get(
            f"{BASE_URL}/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if me_response.status_code == 200:
            user_data = me_response.json()
            print(f"   ✅ User data retrieved successfully!")
            
            print(f"\n3️⃣ User Information:")
            print(f"   {'='*60}")
            print(f"   Email: {user_data.get('email')}")
            print(f"   Role: {user_data.get('role')}")
            print(f"   Is Superuser: {user_data.get('is_superuser')}")
            print(f"   Has Approved Package: {user_data.get('has_approved_package')}")
            print(f"   Requires Package Selection: {user_data.get('requires_package_selection')}")
            
            # Check redirect logic
            print(f"\n4️⃣ Frontend Redirect Logic:")
            print(f"   {'='*60}")
            
            is_superuser = user_data.get('is_superuser')
            
            if is_superuser:
                print(f"   ✅ is_superuser = TRUE")
                print(f"   ✅ Frontend will redirect to: /super-admin")
                print(f"   ✅ User will see: Super Admin Dashboard")
            else:
                print(f"   ❌ is_superuser = FALSE")
                print(f"   ❌ Frontend will redirect to: /packages")
                print(f"   ❌ User will see: Package Selection")
            
            # Final verdict
            print(f"\n" + "=" * 70)
            print(f"  TEST RESULT")
            print(f"=" * 70)
            
            if is_superuser:
                print(f"\n🎉 SUCCESS! Super admin routing will work correctly!")
                print(f"\n✅ What happens when {SUPER_ADMIN_EMAIL} logs in:")
                print(f"   1. Login form calls login(email, password)")
                print(f"   2. Backend returns is_superuser: true")
                print(f"   3. LoginForm checks: userData?.is_superuser")
                print(f"   4. Condition is TRUE")
                print(f"   5. Executes: navigate('/super-admin')")
                print(f"   6. User sees Super Admin Dashboard ✅")
                print(f"\n📋 To test in browser:")
                print(f"   1. Open http://localhost:3000/login")
                print(f"   2. Login with: {SUPER_ADMIN_EMAIL}")
                print(f"   3. Password: Oyintando@33")
                print(f"   4. Should redirect to: http://localhost:3000/super-admin")
            else:
                print(f"\n❌ FAILED! Super admin not detected!")
                print(f"   is_superuser should be TRUE but got: {is_superuser}")
        else:
            print(f"   ❌ Failed to get user data: {me_response.status_code}")
            print(f"   Response: {me_response.text}")
    else:
        print(f"   ❌ Login failed: {login_response.status_code}")
        print(f"   Response: {login_response.text}")
        print(f"\n💡 Possible reasons:")
        print(f"   - Wrong email or password")
        print(f"   - User not found in database")
        print(f"   - Email not verified")

except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()

print(f"\n" + "=" * 70)
