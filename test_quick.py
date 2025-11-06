#!/usr/bin/env python3
"""
Quick API Test - Uses saved credentials
For full test with password prompt, use: test_api_scraping.py
"""

import requests
import time
import json
import sys

# Configuration
API_URL = "http://localhost:8000"
EMAIL = "asiphe.pamana@sics.co.za"
PASSWORD = input("Enter password: ") if len(sys.argv) == 1 else sys.argv[1]

print("\n" + "=" * 80)
print("🧪 QUICK API TEST - Lead Generation")
print("=" * 80 + "\n")

# Step 1: Check API Health
print("Step 1: Checking API Health...")
try:
    health = requests.get(f"{API_URL}/health", timeout=5)
    if health.status_code == 200:
        print("✅ API is healthy and responding")
    else:
        print(f"⚠️ API returned status: {health.status_code}")
except Exception as e:
    print(f"❌ Cannot connect to API: {e}")
    print(f"\nMake sure FastAPI is running on {API_URL}")
    exit(1)

print()

# Step 2: Login
print("Step 2: Logging in...")
try:
    login_resp = requests.post(
        f"{API_URL}/api/v1/auth/login",
        data={"username": EMAIL, "password": PASSWORD},
        timeout=10
    )
    
    if login_resp.status_code != 200:
        print(f"❌ Login failed: {login_resp.status_code}")
        print(f"Response: {login_resp.text}")
        exit(1)
    
    token = login_resp.json()["access_token"]
    print(f"✅ Login successful!")
    print(f"   User: {EMAIL}")
    
except Exception as e:
    print(f"❌ Login error: {e}")
    exit(1)

print()

# Step 3: Create Scraping Job
print("=" * 80)
print("Step 3: Creating Lead Generation Job")
print("=" * 80)

job_request = {
    "query": "marketing agencies",
    "location": "East London, South Africa",
    "max_results": 3,  # Small number for quick test
    "use_apify": True
}

print(f"Query:       {job_request['query']}")
print(f"Location:    {job_request['location']}")
print(f"Max Results: {job_request['max_results']}")
print()

try:
    headers = {"Authorization": f"Bearer {token}"}
    job_resp = requests.post(
        f"{API_URL}/api/v1/leads/scrape",
        headers=headers,
        json=job_request,
        timeout=10
    )
    
    if job_resp.status_code != 200 and job_resp.status_code != 201:
        print(f"❌ Job creation failed: {job_resp.status_code}")
        print(f"Response: {job_resp.text}")
        exit(1)
    
    job_data = job_resp.json()
    job_id = job_data.get("job_id")
    
    print(f"✅ Job Created!")
    print(f"   Job ID: {job_id}")
    print()
    
except Exception as e:
    print(f"❌ Error creating job: {e}")
    exit(1)

# Step 4: Monitor Progress
print("=" * 80)
print("Step 4: Monitoring Progress (max 2 minutes)")
print("=" * 80)
print()

start_time = time.time()
status_log = set()

for i in range(40):  # Check for up to 2 minutes (40 * 3 seconds)
    try:
        time.sleep(3)
        
        status_resp = requests.get(
            f"{API_URL}/api/v1/scraping-jobs/{job_id}/status",
            headers=headers,
            timeout=5
        )
        
        if status_resp.status_code == 200:
            status_data = status_resp.json()
            status = status_data.get("status", "unknown")
            message = status_data.get("message", "")
            
            # Create status line
            elapsed = int(time.time() - start_time)
            status_line = f"[{elapsed:3d}s] {status.upper():12s} {message}"
            
            # Only print if new or important
            if status_line not in status_log or status in ["completed", "failed"]:
                print(status_line)
                status_log.add(status_line)
            
            # Check if done
            if status in ["completed", "failed"]:
                print()
                break
        
    except Exception as e:
        print(f"⚠️ Error checking status: {e}")

# Step 5: Get Results
print("=" * 80)
print("Step 5: Final Results")
print("=" * 80)
print()

try:
    results_resp = requests.get(
        f"{API_URL}/api/v1/scraping-jobs/{job_id}",
        headers=headers,
        timeout=10
    )
    
    if results_resp.status_code == 200:
        results = results_resp.json()
        
        # Show summary
        if "results" in results:
            res = results["results"]
            
            print("📊 JOB SUMMARY:")
            print("-" * 80)
            print(f"Status:           {results.get('status', 'unknown').upper()}")
            print(f"Total Scraped:    {res.get('total_scraped', 0)}")
            print(f"Leads Created:    {res.get('leads_created', 0)}")
            print(f"Leads Updated:    {res.get('leads_updated', 0)}")
            print(f"Complete Leads:   {res.get('complete_leads', 0)} (email + phone)")
            print(f"Target Reached:   {'✅ Yes' if res.get('target_reached') else '❌ No'}")
            print(f"Batches:          {res.get('batches_processed', 0)}")
            print()
            
            # Success metrics
            total = res.get('total_scraped', 0)
            complete = res.get('complete_leads', 0)
            if total > 0:
                success_rate = (complete / total) * 100
                print(f"Success Rate:     {success_rate:.1f}% (expected: 50-70%)")
                print()
        
        # Show error if any
        if results.get("status") == "failed":
            print("❌ Job failed!")
            if "error" in results:
                print(f"Error: {results['error']}")
            print()
    
except Exception as e:
    print(f"❌ Error getting results: {e}")

print("=" * 80)
print("✅ TEST COMPLETE!")
print("=" * 80)
print()

# Check Celery logs message
print("📝 WHAT TO CHECK:")
print()
print("1. Celery Logs (in the other terminal):")
print("   Look for:")
print("   ✅ 'Layer 1 (Apify): Email already present'")
print("   ✅ 'Layer 2 (Website): Email found'")
print("   ✅ 'Layer 3 (Hunter.io): Email found'")
print("   ✅ 'Complete lead found: has email + phone'")
print()
print("2. Implementation Working:")
print("   ✅ Multi-layer email finding")
print("   ✅ Async website scraping")
print("   ✅ Email + phone filtering")
print()

if complete > 0:
    print("🎉 SUCCESS! Your implementation is working!")
    print(f"   Found {complete} complete leads with email + phone")
else:
    print("ℹ️  No complete leads found (this can be normal)")
    print("   Small businesses often lack public emails")
    print("   Try: Different industry or location")

print()
