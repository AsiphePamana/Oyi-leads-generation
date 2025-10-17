#!/usr/bin/env python3
"""
Test script for Import/Export API endpoints
"""

import requests
import json
import csv
import io

BASE_URL = "http://localhost:8000/api/v1"

def login():
    """Login and get access token"""
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": "recruitment@sics.co.za",
            "password": "Linamandla@33"
        }
    )
    if response.status_code == 200:
        token = response.json()["access_token"]
        print("✅ Login successful")
        return token
    else:
        print(f"❌ Login failed: {response.text}")
        return None

def get_organization(token):
    """Get user's organization"""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/organizations/", headers=headers)
    
    if response.status_code == 200:
        orgs = response.json().get("organizations", [])
        if orgs:
            org_id = orgs[0]["id"]
            org_name = orgs[0]["name"]
            print(f"✅ Organization found: {org_name} (ID: {org_id})")
            return org_id
        else:
            print("❌ No organizations found")
            return None
    else:
        print(f"❌ Failed to get organizations: {response.text}")
        return None

def test_list_members(token, org_id):
    """Test listing organization members"""
    print("\n📋 Testing: List Members")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/team/organizations/{org_id}/members",
        headers=headers
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: Found {data['count']} members")
        for member in data['members']:
            print(f"   - {member['email']} ({member['role']})")
        return True
    else:
        print(f"❌ Failed: {response.text}")
        return False

def test_export_members(token, org_id):
    """Test exporting members to CSV"""
    print("\n📤 Testing: Export Members")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/team/organizations/{org_id}/members/export",
        headers=headers
    )
    
    if response.status_code == 200:
        # Parse CSV
        csv_content = response.text
        reader = csv.DictReader(io.StringIO(csv_content))
        rows = list(reader)
        print(f"✅ Success: Exported {len(rows)} members")
        print(f"   Columns: {', '.join(reader.fieldnames)}")
        
        # Save to file
        with open('exported_members.csv', 'w') as f:
            f.write(csv_content)
        print("   📁 Saved to: exported_members.csv")
        return True
    else:
        print(f"❌ Failed: {response.text}")
        return False

def test_download_template(token, org_id):
    """Test downloading import template"""
    print("\n📄 Testing: Download Template")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/team/organizations/{org_id}/members/template",
        headers=headers
    )
    
    if response.status_code == 200:
        csv_content = response.text
        print("✅ Success: Template downloaded")
        print(f"   Content preview:\n{csv_content[:200]}...")
        
        # Save to file
        with open('import_template.csv', 'w') as f:
            f.write(csv_content)
        print("   📁 Saved to: import_template.csv")
        return True
    else:
        print(f"❌ Failed: {response.text}")
        return False

def test_import_members(token, org_id):
    """Test importing members from CSV"""
    print("\n📥 Testing: Import Members")
    
    # Create test CSV
    csv_content = """Email,First Name,Last Name,Role
test1@example.com,Test,User1,member
test2@example.com,Test,User2,admin
invalid-email,Bad,User,member
"""
    
    # Save test CSV
    with open('test_import.csv', 'w') as f:
        f.write(csv_content)
    
    # Upload
    headers = {"Authorization": f"Bearer {token}"}
    with open('test_import.csv', 'rb') as f:
        files = {'file': ('test_import.csv', f, 'text/csv')}
        response = requests.post(
            f"{BASE_URL}/team/organizations/{org_id}/members/import",
            headers=headers,
            files=files
        )
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Success: Import completed")
        print(f"   Message: {data['message']}")
        
        results = data['results']
        print(f"\n   📊 Results:")
        print(f"      Total processed: {results['total_processed']}")
        print(f"      Success: {len(results['success'])}")
        print(f"      Failed: {len(results['failed'])}")
        print(f"      Skipped: {len(results['skipped'])}")
        
        if results['success']:
            print(f"\n   ✅ Successful:")
            for item in results['success']:
                print(f"      - {item['email']}: {item['action']}")
        
        if results['failed']:
            print(f"\n   ❌ Failed:")
            for item in results['failed']:
                print(f"      - {item['email']}: {item['reason']}")
        
        if results['skipped']:
            print(f"\n   ⏭️  Skipped:")
            for item in results['skipped']:
                print(f"      - {item['email']}: {item['reason']}")
        
        return True
    else:
        print(f"❌ Failed: {response.text}")
        return False

def main():
    """Run all tests"""
    print("=" * 70)
    print("🧪 IMPORT/EXPORT API TESTS")
    print("=" * 70)
    
    # Login
    token = login()
    if not token:
        print("\n❌ Cannot proceed without authentication")
        return
    
    # Get organization
    org_id = get_organization(token)
    if not org_id:
        print("\n❌ Cannot proceed without organization")
        return
    
    # Run tests
    results = {
        "List Members": test_list_members(token, org_id),
        "Export Members": test_export_members(token, org_id),
        "Download Template": test_download_template(token, org_id),
        "Import Members": test_import_members(token, org_id)
    }
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✅ All tests passed!")
    else:
        print(f"⚠️  {total - passed} test(s) failed")

if __name__ == "__main__":
    main()
