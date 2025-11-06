#!/usr/bin/env python3
"""
Test Real Lead Generation via API
"""

import requests
import time
import json
from getpass import getpass

# Configuration
API_URL = "http://localhost:8000"
EMAIL = "asiphe.pamana@sics.co.za"

print("\n")
print("=" * 80)
print("🧪 REAL LEAD GENERATION TEST")
print("=" * 80)
print()

# Step 1: Login
print("Step 1: Login")
print("-" * 80)
print(f"Email: {EMAIL}")
password = getpass("Password: ")
print()

try:
    login_response = requests.post(
        f"{API_URL}/api/v1/auth/login",
        data={"username": EMAIL, "password": password}
    )
    login_response.raise_for_status()
    token = login_response.json()["access_token"]
    print("✅ Login successful!")
    print()
except Exception as e:
    print(f"❌ Login failed: {e}")
    print("Please check your password and try again.")
    exit(1)

# Step 2: Create Scraping Job
print("=" * 80)
print("Step 2: Create Lead Generation Job")
print("-" * 80)

scraping_request = {
    "query": "marketing agencies",
    "location": "East London, South Africa",
    "max_results": 5,
    "use_apify": True
}

print(f"Query: {scraping_request['query']}")
print(f"Location: {scraping_request['location']}")
print(f"Max Results: {scraping_request['max_results']}")
print(f"Using Apify: {scraping_request['use_apify']}")
print()

try:
    headers = {"Authorization": f"Bearer {token}"}
    job_response = requests.post(
        f"{API_URL}/api/v1/leads/scrape",
        headers=headers,
        json=scraping_request
    )
    job_response.raise_for_status()
    job_data = job_response.json()
    job_id = job_data["job_id"]
    
    print(f"✅ Job created! ID: {job_id}")
    print()
except Exception as e:
    print(f"❌ Failed to create job: {e}")
    if hasattr(e, 'response'):
        print(f"Response: {e.response.text}")
    exit(1)

# Step 3: Monitor Progress
print("=" * 80)
print("Step 3: Monitoring Progress")
print("-" * 80)
print()

start_time = time.time()
last_status = None

while True:
    try:
        status_response = requests.get(
            f"{API_URL}/api/v1/scraping-jobs/{job_id}/status",
            headers=headers
        )
        status_response.raise_for_status()
        status_data = status_response.json()
        
        current_status = status_data["status"]
        message = status_data.get("message", "")
        
        # Only print if status changed
        if current_status != last_status or message:
            elapsed = int(time.time() - start_time)
            print(f"[{elapsed}s] {current_status.upper()}: {message}")
            last_status = current_status
        
        # Check if done
        if current_status in ["completed", "failed"]:
            break
        
        # Check timeout (2 minutes)
        if elapsed > 120:
            print("⏱️  Timeout reached (2 minutes)")
            break
        
        time.sleep(3)
        
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        break

print()

# Step 4: Get Final Results
print("=" * 80)
print("Step 4: Final Results")
print("-" * 80)
print()

try:
    results_response = requests.get(
        f"{API_URL}/api/v1/scraping-jobs/{job_id}",
        headers=headers
    )
    results_response.raise_for_status()
    results = results_response.json()
    
    print("JOB RESULTS:")
    print(json.dumps(results, indent=2))
    print()
    
    # Extract key metrics
    if "results" in results:
        res = results["results"]
        print("=" * 80)
        print("📊 SUMMARY")
        print("=" * 80)
        print(f"Total Scraped:      {res.get('total_scraped', 0)}")
        print(f"Leads Created:      {res.get('leads_created', 0)}")
        print(f"Complete Leads:     {res.get('complete_leads', 0)} (email + phone)")
        print(f"Target Reached:     {'✅ Yes' if res.get('target_reached') else '❌ No'}")
        print()
    
    # Get leads
    print("=" * 80)
    print("📋 SAVED LEADS")
    print("=" * 80)
    print()
    
    leads_response = requests.get(
        f"{API_URL}/api/v1/leads?limit=10",
        headers=headers
    )
    leads_response.raise_for_status()
    leads = leads_response.json()
    
    if leads:
        for i, lead in enumerate(leads[:5], 1):
            print(f"{i}. {lead.get('company', 'N/A')}")
            print(f"   Email: {lead.get('email', 'N/A')}")
            print(f"   Phone: {lead.get('phone', 'N/A')}")
            print(f"   Website: {lead.get('website', 'N/A')}")
            print()
    else:
        print("No leads found.")
    
except Exception as e:
    print(f"❌ Error getting results: {e}")

print("=" * 80)
print("✅ TEST COMPLETE!")
print("=" * 80)
print()
print("📝 What to look for in Celery logs:")
print("   ✅ Layer 1 (Apify): Email already present")
print("   ✅ Layer 2 (Website): Attempting website scraping")
print("   ✅ Layer 3 (Hunter.io): Attempting Hunter.io domain search")
print("   ✅ Email verification: True/False")
print("   ✅ Complete lead found: has email + phone")
print()
