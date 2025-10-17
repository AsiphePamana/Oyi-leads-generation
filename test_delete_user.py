#!/usr/bin/env python3
"""
Test delete user endpoint
"""
import requests

# Test the delete user endpoint
def test_delete_endpoint():
    """Test if delete endpoint exists and is accessible"""
    
    # You'll need to replace these with actual values
    base_url = "http://localhost:8000"
    user_id = 999  # Non-existent user for testing
    token = "your-super-admin-token-here"
    
    print("🧪 Testing Delete User Endpoint")
    print("=" * 60)
    
    # Test 1: Check if endpoint exists
    print("\n1️⃣ Testing endpoint accessibility...")
    try:
        response = requests.delete(
            f"{base_url}/api/v1/super-admin/users/{user_id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.text}")
        
        if response.status_code == 401:
            print("   ❌ Unauthorized - Token invalid or missing")
        elif response.status_code == 403:
            print("   ❌ Forbidden - Not a super admin")
        elif response.status_code == 404:
            print("   ✅ Endpoint exists (user not found is expected)")
        elif response.status_code == 200:
            print("   ✅ User deleted successfully")
        else:
            print(f"   ⚠️  Unexpected status: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("   ❌ Cannot connect to backend - is it running?")
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_delete_endpoint()
    print("\n" + "=" * 60)
    print("\n💡 To properly test:")
    print("   1. Get a super admin token from login")
    print("   2. Update the token in this script")
    print("   3. Run again with a real user ID")
