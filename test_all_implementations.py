#!/usr/bin/env python3
"""
Comprehensive Test Suite for All Implementations
Tests: Campaign Deletion, Package Quotas, User SMTP, Celery Worker
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1"

# Test credentials - UPDATE THESE
TEST_EMAIL = "billy@sics.co.za"
TEST_PASSWORD = "Password123"

def print_header(title):
    """Print test section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def print_result(test_name, passed, details=""):
    """Print test result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {test_name}")
    if details:
        print(f"     {details}")

def login():
    """Login and get access token"""
    print_header("🔐 AUTHENTICATION TEST")
    
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": TEST_EMAIL, "password": TEST_PASSWORD}
    )
    
    if response.status_code == 200:
        data = response.json()
        token = data.get("access_token")
        print_result("Login", token is not None, f"Token obtained")
        return token
    else:
        print_result("Login", False, f"Status: {response.status_code}, Error: {response.text}")
        return None

def test_campaign_deletion(token):
    """Test campaign deletion functionality"""
    print_header("🗑️  TEST 1: CAMPAIGN DELETION")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get campaigns
    response = requests.get(f"{BASE_URL}/campaigns/?organization_id=7", headers=headers)
    if response.status_code != 200:
        print_result("Get Campaigns", False, f"Status: {response.status_code}")
        return
    
    campaigns = response.json().get("campaigns", [])
    before_count = len(campaigns)
    print(f"   Campaigns before: {before_count}")
    
    if before_count == 0:
        print_result("Campaign Deletion", True, "No campaigns to delete (already clean)")
        return
    
    # Delete first campaign
    campaign_id = campaigns[0]["id"]
    print(f"   Deleting campaign ID: {campaign_id}")
    
    response = requests.delete(f"{BASE_URL}/campaigns/{campaign_id}", headers=headers)
    
    if response.status_code == 204:
        # Verify deletion
        response = requests.get(f"{BASE_URL}/campaigns/?organization_id=7", headers=headers)
        after_count = len(response.json().get("campaigns", []))
        print(f"   Campaigns after: {after_count}")
        
        passed = after_count == before_count - 1
        print_result("Campaign Deletion", passed, f"Count: {before_count} → {after_count}")
    else:
        print_result("Campaign Deletion", False, f"Status: {response.status_code}, Error: {response.text[:100]}")

def test_package_quota(token):
    """Test package quota enforcement"""
    print_header("📦 TEST 2: PACKAGE QUOTA ENFORCEMENT")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get user info
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    if response.status_code != 200:
        print_result("Get User Info", False, f"Status: {response.status_code}")
        return
    
    user = response.json()
    package = user.get("package", {})
    campaign_limit = package.get("quotas", {}).get("campaigns_limit", 0)
    
    print(f"   Package: {package.get('display_name')}")
    print(f"   Campaign Limit: {campaign_limit}")
    
    # Get current campaigns
    response = requests.get(f"{BASE_URL}/campaigns/?organization_id=7", headers=headers)
    current_count = len(response.json().get("campaigns", []))
    print(f"   Current Campaigns: {current_count}")
    
    # Try to create campaign
    campaign_data = {
        "name": f"Test Campaign {datetime.now().strftime('%H:%M:%S')}",
        "organization_id": 7,
        "subject": "Test Subject",
        "body": "Test Body",
        "target_lead_ids": "[27]",
        "send_immediately": False
    }
    
    response = requests.post(f"{BASE_URL}/campaigns/", json=campaign_data, headers=headers)
    
    if current_count < campaign_limit:
        # Should succeed
        passed = response.status_code == 201
        print_result("Create Campaign (Under Limit)", passed, f"Status: {response.status_code}")
        
        if passed:
            # Try to exceed limit
            for i in range(campaign_limit - current_count):
                campaign_data["name"] = f"Test {i+2}"
                response = requests.post(f"{BASE_URL}/campaigns/", json=campaign_data, headers=headers)
            
            # This should fail
            campaign_data["name"] = "Should Fail"
            response = requests.post(f"{BASE_URL}/campaigns/", json=campaign_data, headers=headers)
            passed = response.status_code == 403
            print_result("Quota Enforcement", passed, f"Status: {response.status_code} (should be 403)")
    else:
        # Should fail - already at limit
        passed = response.status_code == 403
        print_result("Quota Enforcement (At Limit)", passed, f"Status: {response.status_code}")

def test_user_smtp(token):
    """Test user-specific SMTP configuration"""
    print_header("📧 TEST 3: USER-SPECIFIC SMTP")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get SMTP settings
    response = requests.get(f"{BASE_URL}/settings/smtp", headers=headers)
    
    if response.status_code == 200:
        smtp = response.json()
        print(f"   SMTP Host: {smtp.get('smtp_host')}")
        print(f"   SMTP Port: {smtp.get('smtp_port')}")
        print(f"   From Address: {smtp.get('email_from_address')}")
        print(f"   Configured: {smtp.get('is_configured')}")
        
        passed = smtp.get('is_configured', False)
        print_result("SMTP Configuration", passed, "User has SMTP configured")
    else:
        print_result("SMTP Configuration", False, f"Status: {response.status_code}")

def test_celery_worker():
    """Test Celery worker status"""
    print_header("⚙️  TEST 4: CELERY WORKER")
    
    import subprocess
    
    # Check if worker is running
    result = subprocess.run(
        ["ps", "aux"],
        capture_output=True,
        text=True
    )
    
    worker_running = "celery" in result.stdout and "worker" in result.stdout
    print_result("Worker Running", worker_running, "Celery worker process found" if worker_running else "Worker not found")
    
    # Check Redis
    try:
        result = subprocess.run(
            ["redis-cli", "ping"],
            capture_output=True,
            text=True,
            timeout=2
        )
        redis_running = "PONG" in result.stdout
        print_result("Redis Running", redis_running, "Redis responding to ping")
    except:
        print_result("Redis Running", False, "Redis not responding")

def test_email_sending(token):
    """Test email sending with user SMTP"""
    print_header("✉️  TEST 5: EMAIL SENDING (User SMTP)")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create a test campaign
    campaign_data = {
        "name": f"Email Test {datetime.now().strftime('%H:%M:%S')}",
        "organization_id": 7,
        "subject": "Test Email",
        "body": "This is a test email",
        "target_lead_ids": "[27]",
        "send_immediately": True  # Send immediately
    }
    
    response = requests.post(f"{BASE_URL}/campaigns/", json=campaign_data, headers=headers)
    
    if response.status_code == 201:
        campaign = response.json()
        campaign_id = campaign["id"]
        print(f"   Campaign Created: ID {campaign_id}")
        print_result("Campaign Creation", True, "Campaign created successfully")
        
        # Wait a bit for Celery to process
        print("   Waiting for Celery to process (5 seconds)...")
        time.sleep(5)
        
        # Check campaign status
        response = requests.get(f"{BASE_URL}/campaigns/{campaign_id}", headers=headers)
        if response.status_code == 200:
            campaign = response.json()
            status = campaign.get("status")
            emails_sent = campaign.get("emails_sent", 0)
            
            print(f"   Campaign Status: {status}")
            print(f"   Emails Sent: {emails_sent}")
            
            passed = status in ["running", "completed"] or emails_sent > 0
            print_result("Email Sending", passed, f"Status: {status}, Sent: {emails_sent}")
        else:
            print_result("Email Sending", False, "Could not verify campaign status")
    else:
        print_result("Campaign Creation", False, f"Status: {response.status_code}, Error: {response.text[:100]}")

def main():
    """Run all tests"""
    print("\n" + "🧪"*35)
    print("  COMPREHENSIVE TEST SUITE - ALL IMPLEMENTATIONS")
    print("🧪"*35)
    print(f"\nTimestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Base URL: {BASE_URL}")
    
    # Login
    token = login()
    if not token:
        print("\n❌ Authentication failed. Cannot proceed with tests.")
        return
    
    # Run all tests
    try:
        test_campaign_deletion(token)
        test_package_quota(token)
        test_user_smtp(token)
        test_celery_worker()
        test_email_sending(token)
    except Exception as e:
        print(f"\n❌ Test suite error: {e}")
    
    # Summary
    print("\n" + "="*70)
    print("  TEST SUITE COMPLETE")
    print("="*70)
    print("\n✅ Check results above for detailed status of each test")
    print("📝 Documentation: USER_SMTP_IMPLEMENTATION_COMPLETE.md\n")

if __name__ == "__main__":
    main()
