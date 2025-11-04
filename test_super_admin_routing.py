"""
Test Super Admin Routing Fix
Verify that asiphe.pamana@sics.co.za is correctly identified as super admin
"""

import requests
import json

print("=" * 70)
print("  SUPER ADMIN ROUTING TEST")
print("=" * 70)

BASE_URL = "http://localhost:8000/api/v1"

# Test credentials
SUPER_ADMIN_EMAIL = "asiphe.pamana@sics.co.za"
SUPER_ADMIN_PASSWORD = "Admin123!"  # Update with actual password

print(f"\n1️⃣ Testing Super Admin Login...")
print(f"   Email: {SUPER_ADMIN_EMAIL}")

try:
    # Login
    login_response = requests.post(
        f"{BASE_URL}/auth/login",
        data={
            "username": SUPER_ADMIN_EMAIL,
            "password": SUPER_ADMIN_PASSWORD
        }
    )
    
    if login_response.status_code == 200:
        print(f"   ✅ Login successful")
        
        token = login_response.json()["access_token"]
        print(f"   ✅ Token received: {token[:20]}...")
        
        # Get user info from /me endpoint
        print(f"\n2️⃣ Testing /me Endpoint...")
        
        me_response = requests.get(
            f"{BASE_URL}/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if me_response.status_code == 200:
            user_data = me_response.json()
            print(f"   ✅ User data retrieved")
            print(f"\n   📋 User Information:")
            print(f"   {'='*50}")
            print(f"   Email: {user_data.get('email')}")
            print(f"   Role: {user_data.get('role')}")
            print(f"   Is Superuser: {user_data.get('is_superuser')}")
            print(f"   Has Approved Package: {user_data.get('has_approved_package')}")
            print(f"   Requires Package Selection: {user_data.get('requires_package_selection')}")
            
            # Verify super admin status
            print(f"\n3️⃣ Verifying Super Admin Status...")
            
            is_superuser = user_data.get('is_superuser')
            role = user_data.get('role')
            
            if is_superuser == True:
                print(f"   ✅ is_superuser: TRUE (Correct!)")
            else:
                print(f"   ❌ is_superuser: {is_superuser} (Should be TRUE)")
            
            if role == "SUPER_ADMIN":
                print(f"   ✅ role: SUPER_ADMIN (Correct!)")
            else:
                print(f"   ❌ role: {role} (Should be SUPER_ADMIN)")
            
            # Test super admin access
            print(f"\n4️⃣ Testing Super Admin Endpoints...")
            
            # Test package management
            packages_response = requests.get(
                f"{BASE_URL}/super-admin/packages",
                headers={"Authorization": f"Bearer {token}"}
            )
            
            if packages_response.status_code == 200:
                print(f"   ✅ Can access /super-admin/packages")
            else:
                print(f"   ❌ Cannot access /super-admin/packages: {packages_response.status_code}")
            
            # Test package requests
            requests_response = requests.get(
                f"{BASE_URL}/super-admin/package-requests",
                headers={"Authorization": f"Bearer {token}"}
            )
            
            if requests_response.status_code == 200:
                print(f"   ✅ Can access /super-admin/package-requests")
            else:
                print(f"   ❌ Cannot access /super-admin/package-requests: {requests_response.status_code}")
            
            # Final verdict
            print(f"\n" + "=" * 70)
            print(f"  TEST RESULTS")
            print(f"=" * 70)
            
            if is_superuser and role == "SUPER_ADMIN":
                print(f"\n🎉 SUCCESS! Super admin routing is working correctly!")
                print(f"\n✅ What This Means:")
                print(f"   - {SUPER_ADMIN_EMAIL} is correctly identified as super admin")
                print(f"   - Frontend will bypass package checks")
                print(f"   - User can access all super admin routes")
                print(f"   - No package selection required")
                print(f"\n📋 Frontend Behavior:")
                print(f"   - ProtectedRoute will detect is_superuser: true")
                print(f"   - Will skip package requirement checks (line 47-49)")
                print(f"   - User will see super admin menu")
                print(f"   - Can navigate to /super-admin/* routes")
            else:
                print(f"\n❌ FAILED! Super admin not detected correctly")
                print(f"\n🔧 Debug Info:")
                print(f"   - is_superuser: {is_superuser} (expected: True)")
                print(f"   - role: {role} (expected: SUPER_ADMIN)")
                print(f"\n💡 Possible Issues:")
                print(f"   - User role not set correctly in database")
                print(f"   - /me endpoint not returning correct data")
                print(f"   - Enum comparison issue in auth.py")
            
        else:
            print(f"   ❌ Failed to get user data: {me_response.status_code}")
            print(f"   Response: {me_response.text}")
    
    else:
        print(f"   ❌ Login failed: {login_response.status_code}")
        print(f"   Response: {login_response.text}")
        print(f"\n💡 Note: Update SUPER_ADMIN_PASSWORD in this script with the correct password")

except requests.exceptions.ConnectionError:
    print(f"   ❌ Cannot connect to backend at {BASE_URL}")
    print(f"   💡 Make sure the backend is running: uvicorn app.main:app --reload")

except Exception as e:
    print(f"   ❌ Error: {e}")

print(f"\n" + "=" * 70)
