#!/usr/bin/env python3
"""
Test Frontend Authentication Flow
Simulate the exact frontend authentication process
"""
import requests
import json

BASE_URL = "http://192.168.0.177:8000/api/v1"

def test_login_flow():
    """Test the complete login flow like the frontend does"""
    
    print("🔐 Testing Frontend Authentication Flow")
    print("=" * 50)
    
    # Step 1: Login
    print("Step 1: Login...")
    login_data = {
        "email": "admin@sics.co.za",
        "password": "admin123"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Login Status: {response.status_code}")
        
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data["access_token"]
            print(f"✅ Login successful, token received")
            print(f"Token: {access_token[:50]}...")
        else:
            print(f"❌ Login failed: {response.text}")
            return
            
    except Exception as e:
        print(f"❌ Login error: {e}")
        return
    
    # Step 2: Get user data (/auth/me)
    print("\nStep 2: Get user data...")
    
    try:
        response = requests.get(
            f"{BASE_URL}/auth/me",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
        )
        
        print(f"/auth/me Status: {response.status_code}")
        
        if response.status_code == 200:
            user_data = response.json()
            print(f"✅ User data retrieved successfully")
            print(f"User: {user_data['email']} (ID: {user_data['id']})")
            print(f"Role: {user_data['role']}")
            print(f"Package: {user_data.get('package', 'None')}")
        else:
            print(f"❌ /auth/me failed: {response.status_code}")
            print(f"Response: {response.text}")
            
            # Try to get more details
            try:
                error_data = response.json()
                print(f"Error details: {error_data}")
            except:
                print(f"Raw response: {response.text}")
                
    except Exception as e:
        print(f"❌ /auth/me error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 50)

def test_with_different_users():
    """Test with different users to see if it's user-specific"""
    
    users = [
        {"email": "admin@sics.co.za", "password": "admin123"},
        {"email": "lina@powersourceelect.co.za", "password": "Yonny@33"}
    ]
    
    for user in users:
        print(f"\n🧪 Testing with {user['email']}")
        print("-" * 30)
        
        # Login
        try:
            response = requests.post(
                f"{BASE_URL}/auth/login",
                json=user,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                token = response.json()["access_token"]
                print(f"✅ Login: {response.status_code}")
                
                # Test /auth/me
                me_response = requests.get(
                    f"{BASE_URL}/auth/me",
                    headers={"Authorization": f"Bearer {token}"}
                )
                
                print(f"✅ /auth/me: {me_response.status_code}")
                
                if me_response.status_code != 200:
                    print(f"❌ Error: {me_response.text}")
                    
            else:
                print(f"❌ Login failed: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ Error testing {user['email']}: {e}")

if __name__ == "__main__":
    test_login_flow()
    test_with_different_users()
