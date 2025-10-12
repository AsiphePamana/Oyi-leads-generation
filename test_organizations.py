#!/usr/bin/env python3
"""
Test script for organizations and teams functionality
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def get_auth_token():
    """Login and get auth token"""
    login_data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
    if response.status_code == 200:
        return response.json().get("access_token")
    return None

def test_create_organization(token):
    """Test creating an organization"""
    print("🏢 Testing Organization Creation...")
    
    headers = {"Authorization": f"Bearer {token}"}
    org_data = {
        "name": "Test Company",
        "description": "A test organization for our lead generator",
        "website": "https://testcompany.com"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/organizations/", json=org_data, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    if response.status_code == 200:
        print("✅ Organization created successfully!")
        return response.json().get("id")
    else:
        print("❌ Organization creation failed!")
        return None

def test_create_team(token, org_id):
    """Test creating a team"""
    print("\n👥 Testing Team Creation...")
    
    headers = {"Authorization": f"Bearer {token}"}
    team_data = {
        "name": "Sales Team",
        "description": "Our main sales team for lead generation",
        "organization_id": org_id
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/teams/", json=team_data, headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    if response.status_code == 200:
        print("✅ Team created successfully!")
        return response.json().get("id")
    else:
        print("❌ Team creation failed!")
        return None

def test_list_organizations(token):
    """Test listing organizations"""
    print("\n📋 Testing Organization Listing...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/v1/organizations/", headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    if response.status_code == 200:
        print("✅ Organizations listed successfully!")
        return True
    else:
        print("❌ Organization listing failed!")
        return False

def test_list_teams(token, org_id):
    """Test listing teams in organization"""
    print(f"\n👥 Testing Team Listing for Organization {org_id}...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/v1/teams/organization/{org_id}", headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    if response.status_code == 200:
        print("✅ Teams listed successfully!")
        return True
    else:
        print("❌ Team listing failed!")
        return False

def main():
    print("🚀 Starting Organizations & Teams Tests...\n")
    
    # Get auth token
    token = get_auth_token()
    if not token:
        print("❌ Failed to get auth token")
        return
    
    print("✅ Authentication successful!\n")
    
    # Test organization creation
    org_id = test_create_organization(token)
    if org_id:
        # Test team creation
        team_id = test_create_team(token, org_id)
        
        # Test listing
        test_list_organizations(token)
        test_list_teams(token, org_id)
    
    print("\n🏁 Tests completed!")

if __name__ == "__main__":
    main()
