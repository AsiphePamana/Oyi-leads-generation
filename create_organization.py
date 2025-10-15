#!/usr/bin/env python3
"""
Quick script to create an organization for testing
"""
import requests
import sys

BASE_URL = "http://localhost:8000/api/v1"

def main():
    email = input("Enter your email (or press Enter for 'test@example.com'): ").strip() or "test@example.com"
    password = input("Enter your password (or press Enter for 'password123'): ").strip() or "password123"
    
    # Try to register first (in case user doesn't exist)
    print(f"\nTrying to register user {email}...")
    register_response = requests.post(
        f"{BASE_URL}/auth/register",
        json={
            "email": email,
            "password": password,
            "first_name": "Test",
            "last_name": "User",
            "company_name": "Test Company",
            "role": "admin"
        }
    )
    
    if register_response.status_code in [200, 201]:
        print("✅ User registered successfully!")
    elif "already registered" in register_response.text:
        print("ℹ️  User already exists, proceeding to login...")
    else:
        print(f"⚠️  Registration response: {register_response.text}")
    
    # Login
    print(f"\nLogging in as {email}...")
    login_response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": email,
            "password": password
        }
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.text}")
        print("\nPlease check your credentials and try again.")
        sys.exit(1)
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful!")
    
    # Check if organization already exists
    print("\nChecking for existing organizations...")
    orgs_response = requests.get(f"{BASE_URL}/organizations/", headers=headers)
    
    if orgs_response.status_code == 200:
        orgs = orgs_response.json()
        if orgs and len(orgs) > 0:
            print(f"✅ Organization already exists: {orgs[0]['name']} (ID: {orgs[0]['id']})")
            return
    
    # Create organization
    print("\nCreating organization...")
    org_data = {
        "name": "My Organization",
        "website": "https://example.com",
        "industry": "Technology",
        "size": "1-10"
    }
    
    create_response = requests.post(
        f"{BASE_URL}/organizations/",
        json=org_data,
        headers=headers
    )
    
    if create_response.status_code in [200, 201]:
        org = create_response.json()
        print(f"✅ Organization created successfully!")
        print(f"   Name: {org['name']}")
        print(f"   ID: {org['id']}")
    else:
        print(f"❌ Failed to create organization: {create_response.text}")
        sys.exit(1)

if __name__ == "__main__":
    main()
