"""
Create Super Admin via API
This bypasses the shell and creates the super admin through the API endpoint
"""

import requests
import json

# Configuration
BASE_URL = "https://oyi-backend-v2r6.onrender.com/api/v1"
# BASE_URL = "http://localhost:8000/api/v1"  # For local testing

# Super Admin Details
SUPER_ADMIN_DATA = {
    "email": "asiphe.pamana@sics.co.za",
    "password": "Oyintando@33",
    "first_name": "Asiphe",
    "last_name": "Pamana",
    "company_name": "SICS",
    "secret_key": "oyi-setup-secret-2025"  # Match the secret in setup.py
}

def create_super_admin():
    """Create super admin via API"""
    print("=" * 70)
    print("CREATE SUPER ADMIN VIA API")
    print("=" * 70)
    print(f"\nAPI URL: {BASE_URL}")
    print(f"Email: {SUPER_ADMIN_DATA['email']}")
    print(f"Name: {SUPER_ADMIN_DATA['first_name']} {SUPER_ADMIN_DATA['last_name']}")
    
    try:
        print("\n🚀 Sending request...")
        
        response = requests.post(
            f"{BASE_URL}/setup/create-super-admin",
            json=SUPER_ADMIN_DATA,
            timeout=15
        )
        
        if response.status_code == 200:
            data = response.json()
            print("\n✅ SUCCESS!")
            print("=" * 70)
            print(f"Message: {data.get('message')}")
            print(f"User ID: {data.get('user_id')}")
            print(f"Email: {data.get('email')}")
            print(f"Role: {data.get('role')}")
            print("=" * 70)
            
            print("\n✅ Super Admin created successfully!")
            print("\nYou can now log in with:")
            print(f"  Email: {SUPER_ADMIN_DATA['email']}")
            print(f"  Password: {SUPER_ADMIN_DATA['password']}")
            
            # Test login
            print("\n🧪 Testing login...")
            login_response = requests.post(
                f"{BASE_URL}/auth/login",
                json={
                    "email": SUPER_ADMIN_DATA['email'],
                    "password": SUPER_ADMIN_DATA['password']
                },
                timeout=10
            )
            
            if login_response.status_code == 200:
                login_data = login_response.json()
                print("✅ Login test successful!")
                print(f"   Token: {login_data.get('access_token', '')[:30]}...")
                print(f"   Role: {login_data.get('user', {}).get('role', 'N/A')}")
            else:
                print(f"⚠️  Login test failed: {login_response.status_code}")
                print(f"   Response: {login_response.text}")
            
            return True
            
        else:
            print(f"\n❌ FAILED!")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("\n❌ Request timed out")
        print("The server might be slow or unavailable")
        return False
    except requests.exceptions.ConnectionError:
        print("\n❌ Connection error")
        print("Could not connect to the server")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("  SUPER ADMIN SETUP VIA API")
    print("  No shell access required!")
    print("=" * 70)
    
    success = create_super_admin()
    
    if success:
        print("\n" + "=" * 70)
        print("  ✅ SETUP COMPLETE!")
        print("=" * 70)
        print("\nNext steps:")
        print("  1. Run: python test_package_workflow_production.py")
        print("  2. Verify the complete workflow")
        print("  3. Commit all changes")
        print("=" * 70)
    else:
        print("\n" + "=" * 70)
        print("  ❌ SETUP FAILED")
        print("=" * 70)
        print("\nTroubleshooting:")
        print("  1. Make sure the backend is deployed")
        print("  2. Check if the setup endpoint is available")
        print("  3. Verify the secret key matches")
        print("=" * 70)
