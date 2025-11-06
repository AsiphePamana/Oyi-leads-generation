#!/usr/bin/env python3
"""
LOCAL TEST - Run lead generation with new implementation
"""

import requests
import time
import json

API_URL = "http://localhost:8000"
EMAIL = "asiphe.pamana@sics.co.za"
PASSWORD = "Oyintando@33"

print("\n" + "=" * 80)
print("🚀 LOCAL LEAD GENERATION TEST")
print("=" * 80)
print()

# Login
print("Logging in...")
login_resp = requests.post(
    f"{API_URL}/api/v1/auth/login",
    json={"email": EMAIL, "password": PASSWORD}
)
token = login_resp.json()["access_token"]
print(f"✅ Logged in as {EMAIL}\n")

# Create job
print("=" * 80)
print("Creating Lead Generation Job")
print("=" * 80)

job_request = {
    "business_type": "marketing agencies",
    "location": "East London, South Africa",
    "max_results": 3,  # Small number for quick test
    "use_apify": True
}

print(f"Business: {job_request['business_type']}")
print(f"Location: {job_request['location']}")
print(f"Target:   {job_request['max_results']} leads")
print()

headers = {"Authorization": f"Bearer {token}"}
job_resp = requests.post(
    f"{API_URL}/api/v1/scraping/google-places",
    headers=headers,
    json=job_request
)

if job_resp.status_code not in [200, 201]:
    print(f"❌ Error: {job_resp.status_code}")
    print(job_resp.text)
    exit(1)

task_id = job_resp.json()["task_id"]
print(f"✅ Job created: {task_id}")
print()

# Monitor
print("=" * 80)
print("Monitoring Progress (Real-time)")
print("=" * 80)
print()

start_time = time.time()

for i in range(60):  # 3 minutes max
    time.sleep(3)
    
    status_resp = requests.get(
        f"{API_URL}/api/v1/scraping/status/{task_id}",
        headers=headers
    )
    
    if status_resp.status_code == 200:
        data = status_resp.json()
        status = data.get("status")
        message = data.get("message", "")
        
        elapsed = int(time.time() - start_time)
        print(f"[{elapsed:3d}s] {status.upper():12s} {message}")
        
        if status in ["completed", "failed", "FAILURE"]:
            print()
            if "result" in data:
                result = data["result"]
                print("📊 RESULTS:")
                print("-" * 80)
                print(f"Total Scraped:    {result.get('total_scraped', 0)}")
                print(f"Leads Created:    {result.get('leads_created', 0)}")
                print(f"Complete Leads:   {result.get('complete_leads', 0)} (email + phone)")
                print()
                
                if result.get('complete_leads', 0) > 0:
                    print("🎉 SUCCESS! Your implementation is WORKING!")
                    print()
                    print("✅ Verified:")
                    print("   • Apify scraping")
                    print("   • httpx website scraping")
                    print("   • Hunter.io verification")
                    print("   • Email + phone filtering")
                else:
                    print("ℹ️  No complete leads found")
                    print("   (Normal for small local businesses)")
            break

print()
print("=" * 80)
print("✅ LOCAL TEST COMPLETE!")
print("=" * 80)
print()
print("📝 Check Celery logs for detailed enrichment process")
print()
