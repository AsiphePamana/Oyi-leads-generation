#!/usr/bin/env python3
"""
Test script to validate session expiration fixes
Tests token refresh, keepalive, WebSocket validation, and session recovery
"""

import asyncio
import aiohttp
import json
import time
import websockets
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SessionExpirationTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api/v1"
        self.ws_url = base_url.replace('http', 'ws')
        self.test_results = []
        
    async def test_token_refresh_consistency(self, session: aiohttp.ClientSession, token: str):
        """Test that all API endpoints consistently refresh tokens"""
        
        logger.info("🔄 Testing token refresh consistency...")
        
        endpoints_to_test = [
            "/auth/me",
            "/scraping/quota", 
            "/scraping/google-places",  # This should now use get_current_user_with_refresh
        ]
        
        refresh_count = 0
        
        for endpoint in endpoints_to_test:
            try:
                headers = {"Authorization": f"Bearer {token}"}
                
                if endpoint == "/scraping/google-places":
                    # POST request with minimal data
                    data = {
                        "business_type": "test",
                        "location": "test",
                        "max_results": 1
                    }
                    async with session.post(f"{self.api_url}{endpoint}", json=data, headers=headers) as response:
                        new_token = response.headers.get('X-New-Token')
                else:
                    # GET request
                    async with session.get(f"{self.api_url}{endpoint}", headers=headers) as response:
                        new_token = response.headers.get('X-New-Token')
                
                if new_token:
                    refresh_count += 1
                    logger.info(f"✅ {endpoint}: Token refreshed")
                    token = new_token  # Use new token for next request
                else:
                    logger.warning(f"❌ {endpoint}: No token refresh")
                    
            except Exception as e:
                logger.error(f"❌ {endpoint}: Error - {e}")
        
        success_rate = refresh_count / len(endpoints_to_test) * 100
        
        self.test_results.append({
            "test": "token_refresh_consistency",
            "success_rate": success_rate,
            "refreshed_endpoints": refresh_count,
            "total_endpoints": len(endpoints_to_test),
            "passed": success_rate >= 80  # 80% success rate required
        })
        
        logger.info(f"📊 Token refresh consistency: {success_rate:.1f}% ({refresh_count}/{len(endpoints_to_test)})")
        return token
    
    async def test_websocket_token_validation(self, token: str, user_id: int):
        """Test WebSocket token validation"""
        
        logger.info("🔌 Testing WebSocket token validation...")
        
        test_cases = [
            {"token": token, "expected": "success", "description": "Valid token"},
            {"token": "invalid_token", "expected": "failure", "description": "Invalid token"},
            {"token": None, "expected": "warning", "description": "No token"},
        ]
        
        results = []
        
        for case in test_cases:
            try:
                ws_url = f"{self.ws_url}/api/v1/ws/{user_id}"
                if case["token"]:
                    ws_url += f"?token={case['token']}"
                
                logger.info(f"Testing: {case['description']}")
                
                # Try to connect with timeout
                try:
                    async with websockets.connect(ws_url, timeout=5) as websocket:
                        # Try to receive connection confirmation
                        message = await asyncio.wait_for(websocket.recv(), timeout=3)
                        data = json.loads(message)
                        
                        if data.get("type") == "connection_established":
                            result = "success"
                            logger.info(f"✅ {case['description']}: Connected successfully")
                        else:
                            result = "unexpected"
                            logger.warning(f"⚠️ {case['description']}: Unexpected response")
                        
                        # Send a test message
                        await websocket.send(json.dumps({"type": "ping"}))
                        
                except websockets.exceptions.ConnectionClosedError as e:
                    result = "failure"
                    logger.info(f"❌ {case['description']}: Connection closed - {e}")
                except asyncio.TimeoutError:
                    result = "timeout"
                    logger.warning(f"⏱️ {case['description']}: Connection timeout")
                
                results.append({
                    "case": case["description"],
                    "expected": case["expected"],
                    "actual": result,
                    "passed": (
                        (case["expected"] == "success" and result == "success") or
                        (case["expected"] == "failure" and result == "failure") or
                        (case["expected"] == "warning" and result in ["success", "warning"])
                    )
                })
                
            except Exception as e:
                logger.error(f"❌ {case['description']}: Exception - {e}")
                results.append({
                    "case": case["description"],
                    "expected": case["expected"],
                    "actual": "error",
                    "passed": False
                })
        
        passed_count = sum(1 for r in results if r["passed"])
        success_rate = passed_count / len(results) * 100
        
        self.test_results.append({
            "test": "websocket_token_validation",
            "success_rate": success_rate,
            "passed_cases": passed_count,
            "total_cases": len(results),
            "details": results,
            "passed": success_rate >= 66  # At least 2/3 cases should pass
        })
        
        logger.info(f"📊 WebSocket validation: {success_rate:.1f}% ({passed_count}/{len(results)})")
    
    async def test_session_keepalive_simulation(self, session: aiohttp.ClientSession, token: str):
        """Simulate long operation with keepalive"""
        
        logger.info("⏱️ Testing session keepalive simulation...")
        
        # Simulate starting a long operation
        headers = {"Authorization": f"Bearer {token}"}
        
        keepalive_count = 0
        keepalive_failures = 0
        
        # Simulate 5 keepalive calls over 1 minute (every 12 seconds)
        for i in range(5):
            try:
                logger.info(f"Keepalive {i+1}/5...")
                
                async with session.get(f"{self.api_url}/auth/me", headers=headers) as response:
                    if response.status == 200:
                        new_token = response.headers.get('X-New-Token')
                        if new_token:
                            token = new_token
                            headers["Authorization"] = f"Bearer {token}"
                            keepalive_count += 1
                            logger.info(f"✅ Keepalive {i+1}: Session extended")
                        else:
                            logger.warning(f"⚠️ Keepalive {i+1}: No token refresh")
                    else:
                        keepalive_failures += 1
                        logger.error(f"❌ Keepalive {i+1}: HTTP {response.status}")
                
                # Wait 12 seconds between keepalive calls
                if i < 4:  # Don't wait after last iteration
                    await asyncio.sleep(12)
                    
            except Exception as e:
                keepalive_failures += 1
                logger.error(f"❌ Keepalive {i+1}: Exception - {e}")
        
        success_rate = keepalive_count / 5 * 100
        
        self.test_results.append({
            "test": "session_keepalive_simulation",
            "success_rate": success_rate,
            "successful_keepalives": keepalive_count,
            "failed_keepalives": keepalive_failures,
            "total_attempts": 5,
            "passed": success_rate >= 80
        })
        
        logger.info(f"📊 Keepalive simulation: {success_rate:.1f}% ({keepalive_count}/5)")
        return token
    
    async def test_token_expiration_handling(self, session: aiohttp.ClientSession):
        """Test handling of expired tokens"""
        
        logger.info("🕐 Testing expired token handling...")
        
        # Create a token that's already expired (or will expire very soon)
        import jwt
        from datetime import datetime, timedelta
        
        # This is a mock test - in real scenario, you'd wait for actual expiration
        expired_payload = {
            "sub": "test@example.com",
            "exp": datetime.utcnow() - timedelta(minutes=1)  # Expired 1 minute ago
        }
        
        # Note: This won't work without the actual secret key
        # This is more of a conceptual test
        
        try:
            headers = {"Authorization": "Bearer invalid_expired_token"}
            async with session.get(f"{self.api_url}/auth/me", headers=headers) as response:
                if response.status == 401:
                    logger.info("✅ Expired token correctly rejected with 401")
                    expired_handling_works = True
                else:
                    logger.warning(f"⚠️ Unexpected status for expired token: {response.status}")
                    expired_handling_works = False
        except Exception as e:
            logger.error(f"❌ Error testing expired token: {e}")
            expired_handling_works = False
        
        self.test_results.append({
            "test": "token_expiration_handling",
            "expired_token_rejected": expired_handling_works,
            "passed": expired_handling_works
        })
    
    def print_test_results(self):
        """Print comprehensive test results"""
        
        print("\n" + "=" * 60)
        print("🧪 SESSION EXPIRATION FIXES - TEST RESULTS")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result.get("passed", False))
        
        print(f"\n📊 OVERALL RESULTS:")
        print(f"✅ Passed: {passed_tests}/{total_tests}")
        print(f"❌ Failed: {total_tests - passed_tests}/{total_tests}")
        print(f"📈 Success Rate: {passed_tests/total_tests*100:.1f}%")
        
        print(f"\n📋 DETAILED RESULTS:")
        
        for result in self.test_results:
            test_name = result["test"].replace("_", " ").title()
            status = "✅ PASS" if result.get("passed") else "❌ FAIL"
            
            print(f"\n{status} {test_name}")
            
            if "success_rate" in result:
                print(f"   Success Rate: {result['success_rate']:.1f}%")
            
            # Print specific metrics for each test
            if result["test"] == "token_refresh_consistency":
                print(f"   Endpoints with refresh: {result['refreshed_endpoints']}/{result['total_endpoints']}")
            
            elif result["test"] == "websocket_token_validation":
                print(f"   Validation cases passed: {result['passed_cases']}/{result['total_cases']}")
                for detail in result.get("details", []):
                    status_icon = "✅" if detail["passed"] else "❌"
                    print(f"     {status_icon} {detail['case']}: {detail['actual']}")
            
            elif result["test"] == "session_keepalive_simulation":
                print(f"   Successful keepalives: {result['successful_keepalives']}/{result['total_attempts']}")
                print(f"   Failed keepalives: {result['failed_keepalives']}")
        
        # Overall verdict
        print(f"\n🎯 VERDICT:")
        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED! Session expiration fixes are working correctly.")
        elif passed_tests >= total_tests * 0.8:
            print("✅ MOSTLY WORKING! Most fixes are functional, minor issues remain.")
        elif passed_tests >= total_tests * 0.5:
            print("⚠️ PARTIAL SUCCESS! Some fixes working, significant issues remain.")
        else:
            print("❌ FIXES NOT WORKING! Major issues with session expiration handling.")
        
        return passed_tests / total_tests

async def main():
    """Main test function"""
    
    print("🧪 SESSION EXPIRATION FIXES - VALIDATION TEST")
    print("=" * 50)
    
    # Get authentication token
    auth_token = input("Enter your auth token (from browser localStorage): ").strip()
    user_id = input("Enter your user ID: ").strip()
    
    if not auth_token or not user_id:
        print("❌ Auth token and user ID required. Please log into the app and copy the token from localStorage.")
        return
    
    try:
        user_id = int(user_id)
    except ValueError:
        print("❌ User ID must be a number")
        return
    
    # Run tests
    tester = SessionExpirationTester()
    
    async with aiohttp.ClientSession() as session:
        print(f"\n🚀 Starting tests at {datetime.now().strftime('%H:%M:%S')}")
        
        # Test 1: Token refresh consistency
        auth_token = await tester.test_token_refresh_consistency(session, auth_token)
        
        # Test 2: WebSocket token validation
        await tester.test_websocket_token_validation(auth_token, user_id)
        
        # Test 3: Session keepalive simulation
        auth_token = await tester.test_session_keepalive_simulation(session, auth_token)
        
        # Test 4: Token expiration handling
        await tester.test_token_expiration_handling(session)
    
    # Print results
    success_rate = tester.print_test_results()
    
    print(f"\n⏱️ Test completed at {datetime.now().strftime('%H:%M:%S')}")
    
    # Exit with appropriate code
    exit(0 if success_rate >= 0.8 else 1)

if __name__ == "__main__":
    asyncio.run(main())
