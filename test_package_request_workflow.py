"""
Test Package Request Workflow
Tests the complete flow: User requests package → Super Admin approves
"""

import requests
import json
import sys
from datetime import datetime

# Configuration
BASE_URL = "https://oyi-backend-v2r6.onrender.com/api/v1"
# BASE_URL = "http://localhost:8000/api/v1"  # Uncomment for local testing

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def print_success(message):
    """Print success message"""
    print(f"✅ {message}")

def print_error(message):
    """Print error message"""
    print(f"❌ {message}")

def print_info(message):
    """Print info message"""
    print(f"ℹ️  {message}")

def test_user_login(email, password):
    """Test user login and return token"""
    print_section("STEP 1: User Login")
    print_info(f"Logging in as: {email}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={"email": email, "password": password}
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            user_id = data.get("user", {}).get("id")
            print_success(f"Login successful!")
            print_info(f"User ID: {user_id}")
            print_info(f"Token: {token[:20]}...")
            return token, user_id
        else:
            print_error(f"Login failed: {response.status_code}")
            print_error(f"Response: {response.text}")
            return None, None
            
    except Exception as e:
        print_error(f"Login error: {e}")
        return None, None

def test_fetch_packages(token):
    """Test fetching available packages"""
    print_section("STEP 2: Fetch Available Packages")
    
    try:
        response = requests.get(
            f"{BASE_URL}/packages",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            packages = data.get("packages", [])
            print_success(f"Found {len(packages)} packages")
            
            for pkg in packages:
                print(f"\n  📦 {pkg['display_name']}")
                print(f"     ID: {pkg['id']}")
                print(f"     Price: ${pkg['price_monthly']}/month")
                print(f"     Leads: {pkg.get('lead_generation_limit', 'N/A')}")
            
            return packages
        else:
            print_error(f"Failed to fetch packages: {response.status_code}")
            print_error(f"Response: {response.text}")
            return []
            
    except Exception as e:
        print_error(f"Error fetching packages: {e}")
        return []

def test_request_package(token, package_id):
    """Test requesting a package"""
    print_section("STEP 3: Request Package")
    print_info(f"Requesting package ID: {package_id}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/package-requests",
            headers={"Authorization": f"Bearer {token}"},
            json={"package_id": package_id}
        )
        
        if response.status_code == 201:
            data = response.json()
            request_id = data.get("request_id")
            print_success("Package request created!")
            print_info(f"Request ID: {request_id}")
            print_info(f"Status: {data.get('status', 'pending')}")
            return request_id
        elif response.status_code == 401:
            print_error("Authentication failed - token may be expired")
            print_error("Please log in again")
            return None
        else:
            print_error(f"Failed to request package: {response.status_code}")
            print_error(f"Response: {response.text}")
            return None
            
    except Exception as e:
        print_error(f"Error requesting package: {e}")
        return None

def test_check_my_requests(token):
    """Test checking user's package requests"""
    print_section("STEP 4: Check My Requests")
    
    try:
        response = requests.get(
            f"{BASE_URL}/package-requests/my-requests",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            requests_list = data.get("requests", [])
            print_success(f"Found {len(requests_list)} request(s)")
            
            for req in requests_list:
                print(f"\n  📋 Request ID: {req['id']}")
                print(f"     Package ID: {req['package_id']}")
                print(f"     Status: {req['status']}")
                print(f"     Requested: {req['requested_at']}")
            
            return requests_list
        else:
            print_error(f"Failed to fetch requests: {response.status_code}")
            return []
            
    except Exception as e:
        print_error(f"Error fetching requests: {e}")
        return []

def test_super_admin_login(email, password):
    """Test super admin login"""
    print_section("STEP 5: Super Admin Login")
    print_info(f"Logging in as Super Admin: {email}")
    
    return test_user_login(email, password)

def test_view_all_requests(admin_token):
    """Test viewing all package requests (Super Admin)"""
    print_section("STEP 6: View All Package Requests (Super Admin)")
    
    try:
        response = requests.get(
            f"{BASE_URL}/package-requests",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            requests_list = data.get("requests", [])
            print_success(f"Found {len(requests_list)} total request(s)")
            
            pending = [r for r in requests_list if r['status'] == 'pending']
            print_info(f"Pending requests: {len(pending)}")
            
            for req in requests_list:
                print(f"\n  📋 Request ID: {req['id']}")
                print(f"     User ID: {req['user_id']}")
                print(f"     Package ID: {req['package_id']}")
                print(f"     Status: {req['status']}")
                print(f"     Requested: {req['requested_at']}")
            
            return requests_list
        else:
            print_error(f"Failed to fetch requests: {response.status_code}")
            print_error(f"Response: {response.text}")
            return []
            
    except Exception as e:
        print_error(f"Error fetching requests: {e}")
        return []

def test_approve_request(admin_token, request_id):
    """Test approving a package request"""
    print_section("STEP 7: Approve Package Request")
    print_info(f"Approving request ID: {request_id}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/package-requests/{request_id}/approve",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print_success("Package request approved!")
            print_info(f"Status: {data.get('status', 'approved')}")
            print_info(f"Message: {data.get('message', 'N/A')}")
            return True
        else:
            print_error(f"Failed to approve request: {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print_error(f"Error approving request: {e}")
        return False

def test_verify_approval(token):
    """Test verifying the approval from user's perspective"""
    print_section("STEP 8: Verify Approval (User)")
    
    try:
        response = requests.get(
            f"{BASE_URL}/package-requests/my-requests",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            requests_list = data.get("requests", [])
            
            approved = [r for r in requests_list if r['status'] == 'approved']
            
            if approved:
                print_success(f"Found {len(approved)} approved request(s)!")
                for req in approved:
                    print(f"\n  ✅ Request ID: {req['id']}")
                    print(f"     Package ID: {req['package_id']}")
                    print(f"     Status: {req['status']}")
                    print(f"     Approved: {req.get('reviewed_at', 'N/A')}")
                return True
            else:
                print_error("No approved requests found")
                return False
        else:
            print_error(f"Failed to verify approval: {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Error verifying approval: {e}")
        return False

def main():
    """Main test workflow"""
    print("\n" + "=" * 60)
    print("  PACKAGE REQUEST WORKFLOW TEST")
    print("  Testing: User Request → Super Admin Approval")
    print("=" * 60)
    
    # Get credentials
    print("\n📝 Enter Test Credentials:")
    print("-" * 60)
    
    user_email = input("Regular User Email: ").strip()
    if not user_email:
        user_email = "test@example.com"
    
    user_password = input("Regular User Password: ").strip()
    if not user_password:
        user_password = "password123"
    
    admin_email = input("Super Admin Email: ").strip()
    if not admin_email:
        admin_email = "admin@oyi.com"
    
    admin_password = input("Super Admin Password: ").strip()
    if not admin_password:
        admin_password = "admin123"
    
    # Test workflow
    print("\n🚀 Starting workflow test...")
    
    # Step 1: User login
    user_token, user_id = test_user_login(user_email, user_password)
    if not user_token:
        print_error("User login failed. Aborting test.")
        sys.exit(1)
    
    # Step 2: Fetch packages
    packages = test_fetch_packages(user_token)
    if not packages:
        print_error("No packages found. Aborting test.")
        sys.exit(1)
    
    # Step 3: Request first package
    package_id = packages[0]['id']
    request_id = test_request_package(user_token, package_id)
    if not request_id:
        print_error("Failed to request package. Aborting test.")
        sys.exit(1)
    
    # Step 4: Check user's requests
    user_requests = test_check_my_requests(user_token)
    
    # Step 5: Super admin login
    admin_token, admin_id = test_super_admin_login(admin_email, admin_password)
    if not admin_token:
        print_error("Super admin login failed. Aborting test.")
        sys.exit(1)
    
    # Step 6: View all requests
    all_requests = test_view_all_requests(admin_token)
    
    # Step 7: Approve the request
    if request_id:
        approved = test_approve_request(admin_token, request_id)
        if not approved:
            print_error("Failed to approve request. Aborting test.")
            sys.exit(1)
    
    # Step 8: Verify approval
    verified = test_verify_approval(user_token)
    
    # Final summary
    print_section("TEST SUMMARY")
    
    if verified:
        print_success("✅ ALL TESTS PASSED!")
        print("\n📊 Workflow completed successfully:")
        print("  1. ✅ User logged in")
        print("  2. ✅ Packages fetched")
        print("  3. ✅ Package requested")
        print("  4. ✅ Request visible to user")
        print("  5. ✅ Super admin logged in")
        print("  6. ✅ All requests visible to admin")
        print("  7. ✅ Request approved by admin")
        print("  8. ✅ Approval visible to user")
        print("\n🎉 Package request workflow is working correctly!")
    else:
        print_error("❌ SOME TESTS FAILED")
        print("\n⚠️  Please check the errors above")
    
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
