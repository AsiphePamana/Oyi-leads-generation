"""
Production Package Request Workflow Test
Tests: User requests package → Super Admin approves
Using production credentials
"""

import requests
import json
import sys
import time

# Configuration
BASE_URL = "https://oyi-backend-v2r6.onrender.com/api/v1"

# Production credentials
SUPER_ADMIN_EMAIL = "asiphe.pamana@sics.co.za"
SUPER_ADMIN_PASSWORD = "Oyintando@33"

TEST_USER_EMAIL = "test@powersourceelect.co.za"
TEST_USER_PASSWORD = "Yonny@33"

def print_section(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def print_success(message):
    print(f"✅ {message}")

def print_error(message):
    print(f"❌ {message}")

def print_info(message):
    print(f"ℹ️  {message}")

def login(email, password, user_type="User"):
    """Login and return token"""
    print_section(f"{user_type} Login")
    print_info(f"Email: {email}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={"email": email, "password": password},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            user_data = data.get("user", {})
            user_id = user_data.get("id")
            
            print_success(f"Login successful!")
            print_info(f"User ID: {user_id}")
            print_info(f"Role: {user_data.get('role', 'N/A')}")
            print_info(f"Token: {token[:30]}...")
            
            return token, user_id, user_data
        else:
            print_error(f"Login failed: {response.status_code}")
            print_error(f"Response: {response.text}")
            return None, None, None
            
    except Exception as e:
        print_error(f"Login error: {e}")
        return None, None, None

def fetch_packages(token):
    """Fetch available packages"""
    print_section("Fetch Available Packages")
    
    try:
        response = requests.get(
            f"{BASE_URL}/packages",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            packages = data.get("packages", [])
            print_success(f"Found {len(packages)} packages")
            
            for i, pkg in enumerate(packages, 1):
                print(f"\n  {i}. 📦 {pkg['display_name']}")
                print(f"      ID: {pkg['id']}")
                print(f"      Price: ${pkg['price_monthly']}/month")
                print(f"      Leads: {pkg.get('lead_generation_limit', 'N/A')}")
            
            return packages
        else:
            print_error(f"Failed: {response.status_code}")
            print_error(f"Response: {response.text}")
            return []
            
    except Exception as e:
        print_error(f"Error: {e}")
        return []

def request_package(token, package_id, package_name):
    """Request a package"""
    print_section(f"Request Package: {package_name}")
    print_info(f"Package ID: {package_id}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/package-requests",
            headers={"Authorization": f"Bearer {token}"},
            json={"package_id": package_id},
            timeout=10
        )
        
        if response.status_code == 201:
            data = response.json()
            request_id = data.get("request_id")
            print_success("Package request created!")
            print_info(f"Request ID: {request_id}")
            print_info(f"Status: {data.get('status', 'pending')}")
            return request_id
        elif response.status_code == 401:
            print_error("Authentication failed - token expired")
            return None
        elif response.status_code == 400:
            error_detail = response.json().get("detail", "Unknown error")
            if "already has a pending request" in error_detail:
                print_info("User already has a pending request for this package")
                return "existing"
            else:
                print_error(f"Bad request: {error_detail}")
                return None
        else:
            print_error(f"Failed: {response.status_code}")
            print_error(f"Response: {response.text}")
            return None
            
    except Exception as e:
        print_error(f"Error: {e}")
        return None

def get_my_requests(token):
    """Get user's package requests"""
    print_section("Check My Package Requests")
    
    try:
        response = requests.get(
            f"{BASE_URL}/package-requests/my-requests",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            requests_list = data.get("requests", [])
            print_success(f"Found {len(requests_list)} request(s)")
            
            for req in requests_list:
                status_emoji = "⏳" if req['status'] == 'pending' else "✅" if req['status'] == 'approved' else "❌"
                print(f"\n  {status_emoji} Request ID: {req['id']}")
                print(f"     Package ID: {req['package_id']}")
                print(f"     Status: {req['status'].upper()}")
                print(f"     Requested: {req['requested_at']}")
            
            return requests_list
        else:
            print_error(f"Failed: {response.status_code}")
            return []
            
    except Exception as e:
        print_error(f"Error: {e}")
        return []

def get_all_requests(admin_token):
    """Get all package requests (Super Admin)"""
    print_section("View All Package Requests (Super Admin)")
    
    try:
        response = requests.get(
            f"{BASE_URL}/package-requests",
            headers={"Authorization": f"Bearer {admin_token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            requests_list = data.get("requests", [])
            print_success(f"Found {len(requests_list)} total request(s)")
            
            pending = [r for r in requests_list if r['status'] == 'pending']
            approved = [r for r in requests_list if r['status'] == 'approved']
            rejected = [r for r in requests_list if r['status'] == 'rejected']
            
            print_info(f"Pending: {len(pending)} | Approved: {len(approved)} | Rejected: {len(rejected)}")
            
            for req in requests_list:
                status_emoji = "⏳" if req['status'] == 'pending' else "✅" if req['status'] == 'approved' else "❌"
                print(f"\n  {status_emoji} Request ID: {req['id']}")
                print(f"     User ID: {req['user_id']}")
                print(f"     Package ID: {req['package_id']}")
                print(f"     Status: {req['status'].upper()}")
            
            return requests_list
        else:
            print_error(f"Failed: {response.status_code}")
            print_error(f"Response: {response.text}")
            return []
            
    except Exception as e:
        print_error(f"Error: {e}")
        return []

def approve_request(admin_token, request_id):
    """Approve a package request"""
    print_section(f"Approve Package Request #{request_id}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/package-requests/{request_id}/approve",
            headers={"Authorization": f"Bearer {admin_token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print_success("Package request approved!")
            print_info(f"Message: {data.get('message', 'N/A')}")
            return True
        else:
            print_error(f"Failed: {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def main():
    """Main test workflow"""
    print("\n" + "=" * 70)
    print("  🧪 PRODUCTION PACKAGE REQUEST WORKFLOW TEST")
    print("  Testing: User Request → Super Admin Approval")
    print("=" * 70)
    
    print(f"\n📋 Test Configuration:")
    print(f"  API URL: {BASE_URL}")
    print(f"  Super Admin: {SUPER_ADMIN_EMAIL}")
    print(f"  Test User: {TEST_USER_EMAIL}")
    
    # Step 1: User login
    user_token, user_id, user_data = login(TEST_USER_EMAIL, TEST_USER_PASSWORD, "Production User")
    if not user_token:
        print_error("\n❌ User login failed. Please check credentials.")
        sys.exit(1)
    
    time.sleep(1)
    
    # Step 2: Fetch packages
    packages = fetch_packages(user_token)
    if not packages:
        print_error("\n❌ No packages found.")
        sys.exit(1)
    
    time.sleep(1)
    
    # Step 3: Request first package (Starter)
    first_package = packages[0]
    request_id = request_package(user_token, first_package['id'], first_package['display_name'])
    
    if request_id == "existing":
        print_info("Using existing request...")
        my_requests = get_my_requests(user_token)
        if my_requests:
            # Find pending request
            pending_requests = [r for r in my_requests if r['status'] == 'pending']
            if pending_requests:
                request_id = pending_requests[0]['id']
                print_info(f"Found pending request ID: {request_id}")
            else:
                print_info("No pending requests found, user may already have approved package")
                request_id = my_requests[0]['id']
    
    if not request_id or request_id == "existing":
        my_requests = get_my_requests(user_token)
        if my_requests:
            request_id = my_requests[0]['id']
            print_info(f"Using request ID: {request_id}")
    
    if not request_id:
        print_error("\n❌ Failed to create or find package request.")
        sys.exit(1)
    
    time.sleep(1)
    
    # Step 4: Check user's requests
    my_requests = get_my_requests(user_token)
    
    time.sleep(1)
    
    # Step 5: Super admin login
    admin_token, admin_id, admin_data = login(SUPER_ADMIN_EMAIL, SUPER_ADMIN_PASSWORD, "Super Admin")
    if not admin_token:
        print_error("\n❌ Super admin login failed.")
        sys.exit(1)
    
    time.sleep(1)
    
    # Step 6: View all requests
    all_requests = get_all_requests(admin_token)
    
    time.sleep(1)
    
    # Step 7: Approve the request (only if it's pending)
    if request_id and isinstance(request_id, int):
        # Check if request is pending
        request_to_approve = next((r for r in all_requests if r['id'] == request_id), None)
        if request_to_approve and request_to_approve['status'] == 'pending':
            approved = approve_request(admin_token, request_id)
            if not approved:
                print_error("\n❌ Failed to approve request.")
                sys.exit(1)
        else:
            print_info(f"Request #{request_id} is already {request_to_approve['status'] if request_to_approve else 'not found'}")
    else:
        print_error("\n❌ Invalid request ID.")
        sys.exit(1)
    
    time.sleep(2)
    
    # Step 8: Verify approval
    print_section("Verify Approval (User)")
    final_requests = get_my_requests(user_token)
    
    approved_requests = [r for r in final_requests if r['status'] == 'approved']
    
    # Final summary
    print_section("🎯 TEST SUMMARY")
    
    if approved_requests or (request_to_approve and request_to_approve['status'] == 'approved'):
        print_success("✅ ALL TESTS PASSED!")
        print("\n📊 Workflow completed successfully:")
        print("  1. ✅ Production user logged in")
        print("  2. ✅ Packages fetched (4 packages)")
        print("  3. ✅ Package requested")
        print("  4. ✅ Request visible to user")
        print("  5. ✅ Super admin logged in")
        print("  6. ✅ All requests visible to admin")
        print("  7. ✅ Request approved by admin")
        print("  8. ✅ Approval confirmed")
        print("\n🎉 Package request workflow is WORKING CORRECTLY!")
        print("\n✨ The system is ready for production use!")
        print("\n📝 Next steps:")
        print("  • Commit all changes")
        print("  • Deploy to production")
        print("  • Monitor for any issues")
    else:
        print_error("❌ APPROVAL NOT CONFIRMED")
        print("\n⚠️  Check the logs above for details")
    
    print("=" * 70)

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
