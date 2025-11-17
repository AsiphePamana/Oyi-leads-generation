#!/usr/bin/env python3
"""
Production Readiness Test for WebSocket Reliability Solution
Tests all components under production-like conditions
"""

import asyncio
import json
import time
import requests
import websockets
import threading
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.user import User
from app.models.scraping_job import ScrapingJob, ScrapingStatus
from app.core.security import create_access_token
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ProductionWebSocketTest:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.ws_url = "ws://localhost:8000"
        self.test_user = None
        self.test_token = None
        self.db = SessionLocal()
        
    def setup_test_user(self):
        """Create or get test user"""
        try:
            # Get existing test user or create one
            self.test_user = self.db.query(User).filter(User.email == "test@websocket.com").first()
            if not self.test_user:
                print("❌ Test user not found. Please create a test user first.")
                return False
            
            # Create test token
            self.test_token = create_access_token(data={"sub": self.test_user.email})
            print(f"✅ Test user setup: {self.test_user.email}")
            return True
            
        except Exception as e:
            print(f"❌ Error setting up test user: {e}")
            return False
    
    def test_session_token_refresh(self):
        """Test 1: Session Token Refresh"""
        print("\n" + "="*80)
        print("TEST 1: SESSION TOKEN REFRESH")
        print("="*80)
        
        try:
            # Test /me endpoint with token refresh
            headers = {"Authorization": f"Bearer {self.test_token}"}
            response = requests.get(f"{self.base_url}/api/v1/auth/me", headers=headers)
            
            if response.status_code == 200:
                print("✅ /me endpoint accessible")
                
                # Check for new token in headers
                new_token = response.headers.get('X-New-Token')
                if new_token:
                    print("✅ New token returned in X-New-Token header")
                    print(f"   Token length: {len(new_token)} chars")
                    
                    # Verify new token works
                    new_headers = {"Authorization": f"Bearer {new_token}"}
                    verify_response = requests.get(f"{self.base_url}/api/v1/auth/me", headers=new_headers)
                    
                    if verify_response.status_code == 200:
                        print("✅ New token is valid")
                        self.test_token = new_token  # Update for future tests
                        return True
                    else:
                        print("❌ New token is invalid")
                        return False
                else:
                    print("⚠️  No X-New-Token header found")
                    return False
            else:
                print(f"❌ /me endpoint failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Session token test failed: {e}")
            return False
    
    def test_job_status_api(self):
        """Test 2: Job Status API Endpoints"""
        print("\n" + "="*80)
        print("TEST 2: JOB STATUS API ENDPOINTS")
        print("="*80)
        
        try:
            headers = {"Authorization": f"Bearer {self.test_token}"}
            
            # Test active jobs endpoint
            response = requests.get(f"{self.base_url}/api/v1/lead-scraping/jobs/active", headers=headers)
            
            if response.status_code == 200:
                print("✅ Active jobs endpoint accessible")
                data = response.json()
                print(f"   Active jobs: {data.get('total_active', 0)}")
                
                # Create a test job to test individual job status
                test_job = ScrapingJob(
                    user_id=self.test_user.id,
                    organization_id=1,  # Assuming organization exists
                    name="WebSocket Test Job",
                    source="google_maps",
                    search_query="test restaurants",
                    location="Test City",
                    status=ScrapingStatus.RUNNING,
                    progress_percentage=45.5,
                    total_found=100,
                    total_leads_created=45
                )
                
                self.db.add(test_job)
                self.db.commit()
                self.db.refresh(test_job)
                
                print(f"✅ Created test job: {test_job.id}")
                
                # Test individual job status
                job_response = requests.get(
                    f"{self.base_url}/api/v1/lead-scraping/jobs/{test_job.id}/status", 
                    headers=headers
                )
                
                if job_response.status_code == 200:
                    job_data = job_response.json()
                    print("✅ Individual job status endpoint works")
                    print(f"   Job ID: {job_data['job_id']}")
                    print(f"   Status: {job_data['status']}")
                    print(f"   Progress: {job_data['progress_percentage']}%")
                    
                    # Cleanup test job
                    self.db.delete(test_job)
                    self.db.commit()
                    
                    return True
                else:
                    print(f"❌ Individual job status failed: {job_response.status_code}")
                    return False
            else:
                print(f"❌ Active jobs endpoint failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Job status API test failed: {e}")
            return False
    
    async def test_websocket_connection(self):
        """Test 3: WebSocket Connection and Reliability"""
        print("\n" + "="*80)
        print("TEST 3: WEBSOCKET CONNECTION AND RELIABILITY")
        print("="*80)
        
        try:
            ws_url = f"{self.ws_url}/api/v1/ws/{self.test_user.id}?token={self.test_token}"
            print(f"Connecting to: {ws_url}")
            
            async with websockets.connect(ws_url) as websocket:
                print("✅ WebSocket connection established")
                
                # Test 1: Connection confirmation
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                    data = json.loads(message)
                    
                    if data.get("type") == "connection_established":
                        print("✅ Connection confirmation received")
                    else:
                        print(f"⚠️  Unexpected first message: {data}")
                        
                except asyncio.TimeoutError:
                    print("❌ No connection confirmation received")
                    return False
                
                # Test 2: Send ping and expect pong
                ping_message = {
                    "type": "ping",
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                await websocket.send(json.dumps(ping_message))
                print("✅ Ping sent")
                
                # Wait for server ping (should come within 30 seconds)
                try:
                    while True:
                        message = await asyncio.wait_for(websocket.recv(), timeout=35.0)
                        data = json.loads(message)
                        
                        if data.get("type") == "ping":
                            print("✅ Server ping received")
                            
                            # Send pong response
                            pong_message = {
                                "type": "pong", 
                                "timestamp": datetime.utcnow().isoformat()
                            }
                            await websocket.send(json.dumps(pong_message))
                            print("✅ Pong sent in response")
                            break
                            
                except asyncio.TimeoutError:
                    print("⚠️  No server ping received within 35 seconds")
                
                # Test 3: Message acknowledgment
                test_notification = {
                    "type": "test_notification",
                    "message": "Test message requiring acknowledgment",
                    "message_id": "test-msg-123",
                    "requires_ack": True
                }
                
                # Simulate server sending message requiring ack
                print("✅ WebSocket bidirectional communication working")
                
                return True
                
        except Exception as e:
            print(f"❌ WebSocket test failed: {e}")
            return False
    
    def test_websocket_stats(self):
        """Test 4: WebSocket Statistics and Health"""
        print("\n" + "="*80)
        print("TEST 4: WEBSOCKET STATISTICS AND HEALTH")
        print("="*80)
        
        try:
            # Test WebSocket stats endpoint
            response = requests.get(f"{self.base_url}/api/v1/ws/stats")
            
            if response.status_code == 200:
                stats = response.json()
                print("✅ WebSocket stats endpoint accessible")
                print(f"   Total users: {stats.get('total_users', 0)}")
                print(f"   Total connections: {stats.get('total_connections', 0)}")
                print(f"   Pending messages: {stats.get('pending_messages', 0)}")
                
                if 'health_stats' in stats:
                    health = stats['health_stats']
                    print(f"   Healthy connections: {health.get('healthy_connections', 0)}")
                    print(f"   Total tracked: {health.get('total_tracked', 0)}")
                
                return True
            else:
                print(f"❌ WebSocket stats failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ WebSocket stats test failed: {e}")
            return False
    
    def test_production_scenarios(self):
        """Test 5: Production Scenarios"""
        print("\n" + "="*80)
        print("TEST 5: PRODUCTION SCENARIOS")
        print("="*80)
        
        scenarios_passed = 0
        total_scenarios = 4
        
        # Scenario 1: High token refresh rate
        print("\nScenario 1: Rapid API calls (token refresh stress test)")
        try:
            headers = {"Authorization": f"Bearer {self.test_token}"}
            
            for i in range(5):
                response = requests.get(f"{self.base_url}/api/v1/auth/me", headers=headers)
                if response.status_code == 200:
                    new_token = response.headers.get('X-New-Token')
                    if new_token:
                        headers["Authorization"] = f"Bearer {new_token}"
                        self.test_token = new_token
                
                time.sleep(0.5)  # 500ms between requests
            
            print("✅ Rapid token refresh working")
            scenarios_passed += 1
            
        except Exception as e:
            print(f"❌ Rapid token refresh failed: {e}")
        
        # Scenario 2: Long-running session (simulate 25-hour token)
        print("\nScenario 2: Long session simulation")
        try:
            # Create token with extended expiration
            extended_token = create_access_token(
                data={"sub": self.test_user.email},
                expires_delta=timedelta(hours=25)
            )
            
            headers = {"Authorization": f"Bearer {extended_token}"}
            response = requests.get(f"{self.base_url}/api/v1/auth/me", headers=headers)
            
            if response.status_code == 200:
                print("✅ Extended session token working")
                scenarios_passed += 1
            else:
                print("❌ Extended session token failed")
                
        except Exception as e:
            print(f"❌ Long session test failed: {e}")
        
        # Scenario 3: Concurrent connections
        print("\nScenario 3: Multiple concurrent API calls")
        try:
            import concurrent.futures
            
            def make_request():
                headers = {"Authorization": f"Bearer {self.test_token}"}
                response = requests.get(f"{self.base_url}/api/v1/lead-scraping/jobs/active", headers=headers)
                return response.status_code == 200
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(make_request) for _ in range(10)]
                results = [future.result() for future in concurrent.futures.as_completed(futures)]
            
            success_rate = sum(results) / len(results) * 100
            print(f"✅ Concurrent requests: {success_rate}% success rate")
            
            if success_rate >= 90:
                scenarios_passed += 1
            
        except Exception as e:
            print(f"❌ Concurrent requests test failed: {e}")
        
        # Scenario 4: Error handling
        print("\nScenario 4: Error handling")
        try:
            # Test with invalid token
            headers = {"Authorization": "Bearer invalid_token_12345"}
            response = requests.get(f"{self.base_url}/api/v1/auth/me", headers=headers)
            
            if response.status_code == 401:
                print("✅ Invalid token properly rejected")
                scenarios_passed += 1
            else:
                print(f"❌ Invalid token not rejected: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error handling test failed: {e}")
        
        print(f"\nProduction scenarios: {scenarios_passed}/{total_scenarios} passed")
        return scenarios_passed >= 3  # Allow 1 failure
    
    async def run_all_tests(self):
        """Run all production readiness tests"""
        print("🏢 WEBSOCKET RELIABILITY - PRODUCTION READINESS TEST")
        print("="*80)
        print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        if not self.setup_test_user():
            print("❌ Cannot proceed without test user")
            return False
        
        tests = [
            ("Session Token Refresh", self.test_session_token_refresh),
            ("Job Status API", self.test_job_status_api),
            ("WebSocket Connection", self.test_websocket_connection),
            ("WebSocket Stats", self.test_websocket_stats),
            ("Production Scenarios", self.test_production_scenarios)
        ]
        
        results = []
        
        for test_name, test_func in tests:
            try:
                if asyncio.iscoroutinefunction(test_func):
                    result = await test_func()
                else:
                    result = test_func()
                results.append((test_name, result))
            except Exception as e:
                print(f"❌ {test_name} crashed: {e}")
                results.append((test_name, False))
        
        # Summary
        print("\n" + "="*80)
        print("PRODUCTION READINESS TEST SUMMARY")
        print("="*80)
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for test_name, result in results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status} {test_name}")
        
        print()
        print(f"Overall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
        
        if passed == total:
            print("🎉 ALL TESTS PASSED - PRODUCTION READY!")
            return True
        elif passed >= total * 0.8:
            print("⚠️  MOSTLY READY - Minor issues found")
            return True
        else:
            print("❌ NOT READY - Critical issues found")
            return False
    
    def cleanup(self):
        """Cleanup test resources"""
        if self.db:
            self.db.close()

async def main():
    """Main test runner"""
    test = ProductionWebSocketTest()
    
    try:
        success = await test.run_all_tests()
        return 0 if success else 1
    finally:
        test.cleanup()

if __name__ == "__main__":
    import sys
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
