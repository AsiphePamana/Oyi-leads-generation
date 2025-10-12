#!/usr/bin/env python3
"""
Simple test script to verify authentication system works
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_registration():
    """Test user registration"""
    print("🧪 Testing User Registration...")
    
    user_data = {
        "email": "test@example.com",
        "password": "testpassword123",
        "role": "member"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=user_data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✅ Registration successful!")
            return True
        elif response.status_code == 400 and "Email already registered" in response.json().get("detail", ""):
            print("✅ User already exists (expected)!")
            return True
        else:
            print("❌ Registration failed!")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_login():
    """Test user login"""
    print("\n🧪 Testing User Login...")
    
    login_data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✅ Login successful!")
            token = response.json().get("access_token")
            return token
        else:
            print("❌ Login failed!")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_protected_endpoint(token):
    """Test protected endpoint"""
    print("\n🧪 Testing Protected Endpoint...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✅ Protected endpoint access successful!")
            return True
        else:
            print("❌ Protected endpoint access failed!")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("🚀 Starting Authentication System Tests...\n")
    
    # Test registration
    if test_registration():
        # Test login
        token = test_login()
        if token:
            # Test protected endpoint
            test_protected_endpoint(token)
    
    print("\n🏁 Tests completed!")

if __name__ == "__main__":
    main()
