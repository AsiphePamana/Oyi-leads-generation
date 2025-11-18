#!/usr/bin/env python3
"""
Test script to validate the concurrency fix for lead generation
Simulates multiple concurrent users starting scraping jobs
"""

import asyncio
import aiohttp
import json
import time
from datetime import datetime

class ConcurrencyTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.test_results = []
        
    async def simulate_user_scraping(self, session, user_id, token, business_type, location):
        """Simulate a user starting a scraping job"""
        
        start_time = time.time()
        
        try:
            # Start scraping job
            scraping_data = {
                "business_type": business_type,
                "location": location,
                "max_results": 5  # Small number for testing
            }
            
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            print(f"🚀 User {user_id}: Starting {business_type} scraping in {location}")
            
            async with session.post(
                f"{self.base_url}/api/v1/lead-scraping/google-places",
                json=scraping_data,
                headers=headers
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    task_id = result.get("task_id")
                    
                    print(f"✅ User {user_id}: Job started, task_id: {task_id}")
                    
                    # Monitor progress for 30 seconds
                    progress_start = time.time()
                    last_status = "pending"
                    
                    while time.time() - progress_start < 30:  # 30 second timeout
                        async with session.get(f"{self.base_url}/api/v1/lead-scraping/status/{task_id}") as status_response:
                            if status_response.status == 200:
                                status_data = await status_response.json()
                                current_status = status_data.get("status", "unknown")
                                
                                if current_status != last_status:
                                    print(f"📊 User {user_id}: Status changed to {current_status}")
                                    last_status = current_status
                                
                                if current_status in ["completed", "failed"]:
                                    break
                        
                        await asyncio.sleep(2)  # Check every 2 seconds
                    
                    end_time = time.time()
                    duration = end_time - start_time
                    
                    self.test_results.append({
                        "user_id": user_id,
                        "business_type": business_type,
                        "location": location,
                        "task_id": task_id,
                        "final_status": last_status,
                        "duration": duration,
                        "success": last_status in ["completed", "in_progress"]
                    })
                    
                    print(f"🏁 User {user_id}: Test completed in {duration:.1f}s, final status: {last_status}")
                    
                else:
                    error_text = await response.text()
                    print(f"❌ User {user_id}: Failed to start job - {response.status}: {error_text}")
                    
                    self.test_results.append({
                        "user_id": user_id,
                        "business_type": business_type,
                        "location": location,
                        "success": False,
                        "error": f"HTTP {response.status}: {error_text}",
                        "duration": time.time() - start_time
                    })
                    
        except Exception as e:
            print(f"❌ User {user_id}: Exception occurred - {e}")
            self.test_results.append({
                "user_id": user_id,
                "business_type": business_type,
                "location": location,
                "success": False,
                "error": str(e),
                "duration": time.time() - start_time
            })
    
    async def run_concurrency_test(self, test_scenarios, auth_token):
        """Run concurrent scraping tests"""
        
        print("🧪 CONCURRENCY TEST STARTING")
        print("=" * 50)
        print(f"Testing {len(test_scenarios)} concurrent users")
        print(f"Test started at: {datetime.now().strftime('%H:%M:%S')}")
        print()
        
        async with aiohttp.ClientSession() as session:
            # Start all users concurrently
            tasks = []
            for i, scenario in enumerate(test_scenarios):
                task = self.simulate_user_scraping(
                    session, 
                    f"User_{i+1}", 
                    auth_token,
                    scenario["business_type"],
                    scenario["location"]
                )
                tasks.append(task)
            
            # Wait for all tasks to complete
            await asyncio.gather(*tasks)
        
        # Print results
        self.print_test_results()
    
    def print_test_results(self):
        """Print comprehensive test results"""
        
        print("\n" + "=" * 50)
        print("🧪 CONCURRENCY TEST RESULTS")
        print("=" * 50)
        
        successful_tests = [r for r in self.test_results if r.get("success", False)]
        failed_tests = [r for r in self.test_results if not r.get("success", False)]
        
        print(f"✅ Successful: {len(successful_tests)}/{len(self.test_results)}")
        print(f"❌ Failed: {len(failed_tests)}/{len(self.test_results)}")
        
        if successful_tests:
            avg_duration = sum(r["duration"] for r in successful_tests) / len(successful_tests)
            print(f"⏱️  Average duration: {avg_duration:.1f}s")
        
        print("\nDetailed Results:")
        for result in self.test_results:
            status_icon = "✅" if result.get("success") else "❌"
            user_id = result["user_id"]
            business_type = result["business_type"]
            duration = result["duration"]
            
            if result.get("success"):
                final_status = result.get("final_status", "unknown")
                print(f"{status_icon} {user_id}: {business_type} - {final_status} ({duration:.1f}s)")
            else:
                error = result.get("error", "Unknown error")
                print(f"{status_icon} {user_id}: {business_type} - FAILED: {error}")
        
        # Verdict
        success_rate = len(successful_tests) / len(self.test_results) * 100
        print(f"\n📊 SUCCESS RATE: {success_rate:.1f}%")
        
        if success_rate >= 80:
            print("🎉 CONCURRENCY FIX WORKING! Multiple users can scrape simultaneously.")
        elif success_rate >= 50:
            print("⚠️  PARTIAL SUCCESS: Some concurrency improvement, but issues remain.")
        else:
            print("❌ CONCURRENCY FIX FAILED: Users still experiencing conflicts.")

def main():
    """Main test function"""
    
    # Test scenarios - different business types and locations
    test_scenarios = [
        {"business_type": "restaurants", "location": "New York, NY"},
        {"business_type": "law firms", "location": "Los Angeles, CA"},
        {"business_type": "dentists", "location": "Chicago, IL"},
        {"business_type": "hotels", "location": "Miami, FL"},
        {"business_type": "gyms", "location": "Austin, TX"}
    ]
    
    # You'll need to provide a valid auth token
    # Get this by logging into the app and copying the token from localStorage
    auth_token = input("Enter your auth token (from browser localStorage): ").strip()
    
    if not auth_token:
        print("❌ Auth token required. Please log into the app and copy the token from localStorage.")
        return
    
    # Run the test
    tester = ConcurrencyTester()
    asyncio.run(tester.run_concurrency_test(test_scenarios, auth_token))

if __name__ == "__main__":
    main()
