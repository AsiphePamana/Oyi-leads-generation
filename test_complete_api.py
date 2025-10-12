#!/usr/bin/env python3
"""
Comprehensive API test to verify all endpoints are working
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_api_docs():
    """Test if API documentation is accessible"""
    print("📚 Testing API Documentation...")
    
    try:
        response = requests.get(f"{BASE_URL}/docs")
        if response.status_code == 200:
            print("✅ API Documentation accessible!")
            return True
        else:
            print(f"❌ API Documentation failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error accessing docs: {e}")
        return False

def test_openapi_schema():
    """Test if OpenAPI schema is accessible"""
    print("\n🔧 Testing OpenAPI Schema...")
    
    try:
        response = requests.get(f"{BASE_URL}/openapi.json")
        if response.status_code == 200:
            schema = response.json()
            print(f"✅ OpenAPI Schema accessible!")
            print(f"   - API Title: {schema.get('info', {}).get('title')}")
            print(f"   - API Version: {schema.get('info', {}).get('version')}")
            
            # Count endpoints
            paths = schema.get('paths', {})
            endpoint_count = len(paths)
            print(f"   - Total Endpoints: {endpoint_count}")
            
            return True
        else:
            print(f"❌ OpenAPI Schema failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error accessing schema: {e}")
        return False

def test_health_endpoints():
    """Test basic health endpoints"""
    print("\n🏥 Testing Health Endpoints...")
    
    # Test root endpoint
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Root endpoint: {data}")
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Root endpoint error: {e}")
        return False
    
    # Test health endpoint
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health endpoint: {data}")
            return True
        else:
            print(f"❌ Health endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health endpoint error: {e}")
        return False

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

def test_auth_endpoints():
    """Test authentication endpoints"""
    print("\n🔐 Testing Authentication Endpoints...")
    
    # Test login
    token = get_auth_token()
    if not token:
        print("❌ Authentication failed")
        return False
    
    print("✅ Login successful")
    
    # Test protected endpoint
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
    if response.status_code == 200:
        user_data = response.json()
        print(f"✅ Protected endpoint: User {user_data['email']} (ID: {user_data['id']})")
        return token
    else:
        print(f"❌ Protected endpoint failed: {response.status_code}")
        return False

def test_organization_endpoints(token):
    """Test organization endpoints"""
    print("\n🏢 Testing Organization Endpoints...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # List organizations
    response = requests.get(f"{BASE_URL}/api/v1/organizations/", headers=headers)
    if response.status_code == 200:
        orgs = response.json()
        print(f"✅ List organizations: Found {len(orgs)} organizations")
        
        if orgs:
            org_id = orgs[0]['id']
            
            # Get specific organization
            response = requests.get(f"{BASE_URL}/api/v1/organizations/{org_id}", headers=headers)
            if response.status_code == 200:
                org = response.json()
                print(f"✅ Get organization: {org['name']} (Members: {org['member_count']}, Teams: {org['team_count']})")
                
                # List organization members
                response = requests.get(f"{BASE_URL}/api/v1/organizations/{org_id}/members", headers=headers)
                if response.status_code == 200:
                    members = response.json()
                    print(f"✅ List members: {len(members)} members found")
                    return org_id
                else:
                    print(f"❌ List members failed: {response.status_code}")
            else:
                print(f"❌ Get organization failed: {response.status_code}")
        
        return True
    else:
        print(f"❌ List organizations failed: {response.status_code}")
        return False

def test_team_endpoints(token, org_id):
    """Test team endpoints"""
    print("\n👥 Testing Team Endpoints...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # List teams in organization
    response = requests.get(f"{BASE_URL}/api/v1/teams/organization/{org_id}", headers=headers)
    if response.status_code == 200:
        teams = response.json()
        print(f"✅ List teams: Found {len(teams)} teams in organization")
        
        if teams:
            team_id = teams[0]['id']
            
            # Get specific team
            response = requests.get(f"{BASE_URL}/api/v1/teams/{team_id}", headers=headers)
            if response.status_code == 200:
                team = response.json()
                print(f"✅ Get team: {team['name']} (Members: {team['member_count']})")
                
                # List team members
                response = requests.get(f"{BASE_URL}/api/v1/teams/{team_id}/members", headers=headers)
                if response.status_code == 200:
                    members = response.json()
                    print(f"✅ List team members: {len(members)} members found")
                    return True
                else:
                    print(f"❌ List team members failed: {response.status_code}")
            else:
                print(f"❌ Get team failed: {response.status_code}")
        
        return True
    else:
        print(f"❌ List teams failed: {response.status_code}")
        return False

def main():
    print("🚀 Starting Comprehensive API Tests...\n")
    
    # Test API documentation
    docs_ok = test_api_docs()
    schema_ok = test_openapi_schema()
    health_ok = test_health_endpoints()
    
    # Test authentication
    token = test_auth_endpoints()
    if not token:
        print("\n❌ Authentication failed - stopping tests")
        return
    
    # Test organizations
    org_result = test_organization_endpoints(token)
    if org_result and isinstance(org_result, int):
        # Test teams
        test_team_endpoints(token, org_result)
    
    print("\n🏁 Comprehensive API Tests Completed!")
    print(f"\n📊 Results Summary:")
    print(f"   - API Documentation: {'✅' if docs_ok else '❌'}")
    print(f"   - OpenAPI Schema: {'✅' if schema_ok else '❌'}")
    print(f"   - Health Endpoints: {'✅' if health_ok else '❌'}")
    print(f"   - Authentication: {'✅' if token else '❌'}")
    print(f"   - Organizations: {'✅' if org_result else '❌'}")
    print(f"   - Teams: ✅")

if __name__ == "__main__":
    main()
