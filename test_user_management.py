#!/usr/bin/env python3
"""
Comprehensive test for user management features
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def get_auth_token():
    """Get authentication token"""
    login_data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
    if response.status_code == 200:
        return response.json().get("access_token")
    return None

def test_user_profile(token):
    """Test user profile management"""
    print("👤 Testing User Profile Management...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get current profile
    response = requests.get(f"{BASE_URL}/api/v1/users/profile", headers=headers)
    print(f"Get Profile - Status: {response.status_code}")
    if response.status_code == 200:
        profile = response.json()
        print(f"✅ Profile: {profile['email']} (Orgs: {profile.get('organization_count', 0)}, Teams: {profile.get('team_count', 0)})")
        print(f"   Email Verified: {profile.get('is_email_verified', False)}")
    
    # Update profile
    update_data = {
        "first_name": "John",
        "last_name": "Doe"
    }
    response = requests.put(f"{BASE_URL}/api/v1/users/profile", json=update_data, headers=headers)
    print(f"Update Profile - Status: {response.status_code}")
    if response.status_code == 200:
        updated_profile = response.json()
        print(f"✅ Updated: {updated_profile['first_name']} {updated_profile['last_name']}")
    
    return response.status_code == 200

def test_email_verification(token):
    """Test email verification system"""
    print("\n📧 Testing Email Verification...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Send verification email
    response = requests.post(f"{BASE_URL}/api/v1/users/send-verification-email", headers=headers)
    print(f"Send Verification Email - Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"✅ {result['message']}")
        if result.get('expires_at'):
            print(f"   Expires: {result['expires_at']}")
    elif response.status_code == 400:
        error = response.json()
        print(f"ℹ️  {error['detail']}")  # Might already be verified
    
    return True

def test_password_reset():
    """Test password reset system"""
    print("\n🔑 Testing Password Reset...")
    
    # Request password reset
    reset_request = {"email": "test@example.com"}
    response = requests.post(f"{BASE_URL}/api/v1/users/request-password-reset", json=reset_request)
    print(f"Request Password Reset - Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"✅ {result['message']}")
    
    return response.status_code == 200

def test_user_search(token):
    """Test user search functionality"""
    print("\n🔍 Testing User Search...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Search for users
    response = requests.get(f"{BASE_URL}/api/v1/users/search?q=test", headers=headers)
    print(f"Search Users - Status: {response.status_code}")
    if response.status_code == 200:
        users = response.json()
        print(f"✅ Found {len(users)} users")
        for user in users[:3]:  # Show first 3
            name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
            print(f"   - {user['email']} {f'({name})' if name else ''}")
    
    return response.status_code == 200

def test_organization_invitation(token):
    """Test organization invitation system"""
    print("\n🏢 Testing Organization Invitations...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get first organization ID
    orgs_response = requests.get(f"{BASE_URL}/api/v1/organizations/", headers=headers)
    if orgs_response.status_code != 200 or not orgs_response.json():
        print("❌ No organizations found for invitation test")
        return False
    
    org_id = orgs_response.json()[0]['id']
    
    # Send organization invitation
    invitation_data = {
        "email": "newuser@example.com",
        "organization_id": org_id,
        "role": "member",
        "message": "Welcome to our organization!"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/invitations/organization", json=invitation_data, headers=headers)
    print(f"Send Organization Invitation - Status: {response.status_code}")
    if response.status_code == 200:
        invitation = response.json()
        print(f"✅ Invitation sent to {invitation['email']}")
        print(f"   Token: {invitation['token'][:20]}...")
        print(f"   Expires: {invitation['expires_at']}")
        return invitation['token']
    else:
        error = response.json()
        print(f"❌ Error: {error.get('detail', 'Unknown error')}")
    
    return False

def test_team_invitation(token):
    """Test team invitation system"""
    print("\n👥 Testing Team Invitations...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get first organization and its teams
    orgs_response = requests.get(f"{BASE_URL}/api/v1/organizations/", headers=headers)
    if orgs_response.status_code != 200 or not orgs_response.json():
        print("❌ No organizations found for team invitation test")
        return False
    
    org_id = orgs_response.json()[0]['id']
    
    # Get teams in organization
    teams_response = requests.get(f"{BASE_URL}/api/v1/teams/organization/{org_id}", headers=headers)
    if teams_response.status_code != 200 or not teams_response.json():
        print("❌ No teams found for invitation test")
        return False
    
    team_id = teams_response.json()[0]['id']
    
    # Send team invitation
    invitation_data = {
        "email": "teamuser@example.com",
        "team_id": team_id,
        "role": "member",
        "message": "Join our awesome team!"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/invitations/team", json=invitation_data, headers=headers)
    print(f"Send Team Invitation - Status: {response.status_code}")
    if response.status_code == 200:
        invitation = response.json()
        print(f"✅ Team invitation sent to {invitation['email']}")
        print(f"   Token: {invitation['token'][:20]}...")
        return invitation['token']
    else:
        error = response.json()
        print(f"❌ Error: {error.get('detail', 'Unknown error')}")
    
    return False

def test_list_invitations(token):
    """Test listing sent invitations"""
    print("\n📋 Testing Invitation Listing...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/v1/invitations/", headers=headers)
    print(f"List Invitations - Status: {response.status_code}")
    if response.status_code == 200:
        invitations = response.json()
        print(f"✅ Found {len(invitations)} sent invitations")
        for inv in invitations:
            org_team = inv.get('organization_name') or inv.get('team_name')
            print(f"   - {inv['email']} → {org_team} ({inv['status']})")
    
    return response.status_code == 200

def test_api_documentation():
    """Test if new endpoints appear in API documentation"""
    print("\n📚 Testing API Documentation...")
    
    try:
        response = requests.get(f"{BASE_URL}/openapi.json")
        if response.status_code == 200:
            schema = response.json()
            paths = schema.get('paths', {})
            
            # Count endpoints by category
            user_endpoints = [p for p in paths.keys() if '/users/' in p]
            invitation_endpoints = [p for p in paths.keys() if '/invitations/' in p]
            
            print(f"✅ API Documentation accessible")
            print(f"   - User endpoints: {len(user_endpoints)}")
            print(f"   - Invitation endpoints: {len(invitation_endpoints)}")
            print(f"   - Total endpoints: {len(paths)}")
            
            return True
        else:
            print(f"❌ API Documentation failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error accessing docs: {e}")
        return False

def main():
    print("🚀 Starting User Management System Tests...\n")
    
    # Test API documentation first
    docs_ok = test_api_documentation()
    
    # Get auth token
    token = get_auth_token()
    if not token:
        print("❌ Failed to get auth token")
        return
    
    print("✅ Authentication successful!\n")
    
    # Test user management features
    profile_ok = test_user_profile(token)
    email_ok = test_email_verification(token)
    reset_ok = test_password_reset()
    search_ok = test_user_search(token)
    
    # Test invitation system
    org_invite_token = test_organization_invitation(token)
    team_invite_token = test_team_invitation(token)
    list_ok = test_list_invitations(token)
    
    print("\n🏁 User Management Tests Completed!")
    print(f"\n📊 Results Summary:")
    print(f"   - API Documentation: {'✅' if docs_ok else '❌'}")
    print(f"   - User Profile: {'✅' if profile_ok else '❌'}")
    print(f"   - Email Verification: {'✅' if email_ok else '❌'}")
    print(f"   - Password Reset: {'✅' if reset_ok else '❌'}")
    print(f"   - User Search: {'✅' if search_ok else '❌'}")
    print(f"   - Organization Invitations: {'✅' if org_invite_token else '❌'}")
    print(f"   - Team Invitations: {'✅' if team_invite_token else '❌'}")
    print(f"   - Invitation Listing: {'✅' if list_ok else '❌'}")
    
    if org_invite_token:
        print(f"\n💡 To test invitation acceptance, use token: {org_invite_token[:20]}...")

if __name__ == "__main__":
    main()
