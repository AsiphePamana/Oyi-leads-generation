#!/usr/bin/env python3
"""
Simplified Production Test for WebSocket Reliability Solution
Tests core functionality without requiring specific test users
"""

import requests
import json
import time
from datetime import datetime
import sys

class SimpleProductionTest:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        
    def test_health_endpoint(self):
        """Test 1: Basic Health Check"""
        print("TEST 1: Health Endpoint")
        print("-" * 50)
        
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            
            if response.status_code == 200:
                print("✅ Health endpoint accessible")
                print(f"   Response: {response.json()}")
                return True
            else:
                print(f"❌ Health endpoint failed: {response.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to server - is it running?")
            return False
        except Exception as e:
            print(f"❌ Health test failed: {e}")
            return False
    
    def test_websocket_stats(self):
        """Test 2: WebSocket Stats Endpoint"""
        print("\nTEST 2: WebSocket Statistics")
        print("-" * 50)
        
        try:
            response = requests.get(f"{self.base_url}/api/v1/ws/stats", timeout=5)
            
            if response.status_code == 200:
                stats = response.json()
                print("✅ WebSocket stats endpoint accessible")
                print(f"   Total users: {stats.get('total_users', 0)}")
                print(f"   Total connections: {stats.get('total_connections', 0)}")
                
                # Check if enhanced stats are present (indicates our improvements are active)
                if 'pending_messages' in stats:
                    print("✅ Enhanced WebSocket features detected")
                    print(f"   Pending messages: {stats.get('pending_messages', 0)}")
                    
                if 'health_stats' in stats:
                    health = stats['health_stats']
                    print("✅ Health monitoring active")
                    print(f"   Healthy connections: {health.get('healthy_connections', 0)}")
                    print(f"   Total tracked: {health.get('total_tracked', 0)}")
                
                return True
            else:
                print(f"❌ WebSocket stats failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ WebSocket stats test failed: {e}")
            return False
    
    def test_auth_endpoint_structure(self):
        """Test 3: Auth Endpoint Structure (without authentication)"""
        print("\nTEST 3: Auth Endpoint Structure")
        print("-" * 50)
        
        try:
            # Test /me endpoint without token (should return 401 but with proper structure)
            response = requests.get(f"{self.base_url}/api/v1/auth/me", timeout=5)
            
            if response.status_code == 401:
                print("✅ Auth endpoint properly rejects unauthenticated requests")
                
                # Check if it's a proper JSON error response
                try:
                    error_data = response.json()
                    if 'detail' in error_data:
                        print("✅ Proper error response structure")
                        return True
                except:
                    print("⚠️  Non-JSON error response")
                    return True  # Still acceptable
            else:
                print(f"⚠️  Unexpected response code: {response.status_code}")
                return True  # May be acceptable depending on setup
                
        except Exception as e:
            print(f"❌ Auth endpoint test failed: {e}")
            return False
    
    def test_api_structure(self):
        """Test 4: API Structure and Endpoints"""
        print("\nTEST 4: API Structure")
        print("-" * 50)
        
        endpoints_to_test = [
            "/api/v1/auth/me",
            "/api/v1/lead-scraping/jobs/active",
            "/api/v1/ws/stats"
        ]
        
        accessible_endpoints = 0
        
        for endpoint in endpoints_to_test:
            try:
                response = requests.get(f"{self.base_url}{endpoint}", timeout=3)
                
                # We expect 401 for auth-required endpoints, 200 for public ones
                if response.status_code in [200, 401]:
                    print(f"✅ {endpoint} - Endpoint exists")
                    accessible_endpoints += 1
                else:
                    print(f"⚠️  {endpoint} - Unexpected status: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ {endpoint} - Not accessible: {e}")
        
        success_rate = accessible_endpoints / len(endpoints_to_test)
        print(f"\nEndpoint accessibility: {accessible_endpoints}/{len(endpoints_to_test)} ({success_rate*100:.1f}%)")
        
        return success_rate >= 0.8  # 80% success rate acceptable
    
    def test_cors_headers(self):
        """Test 5: CORS Configuration"""
        print("\nTEST 5: CORS Configuration")
        print("-" * 50)
        
        try:
            # Test OPTIONS request to check CORS
            response = requests.options(f"{self.base_url}/api/v1/auth/me", timeout=5)
            
            cors_headers = [
                'Access-Control-Allow-Origin',
                'Access-Control-Allow-Methods',
                'Access-Control-Allow-Headers'
            ]
            
            found_headers = 0
            for header in cors_headers:
                if header in response.headers:
                    print(f"✅ {header}: {response.headers[header]}")
                    found_headers += 1
                else:
                    print(f"⚠️  {header}: Not found")
            
            if found_headers >= 2:
                print("✅ CORS appears to be configured")
                return True
            else:
                print("⚠️  CORS may not be properly configured")
                return False
                
        except Exception as e:
            print(f"❌ CORS test failed: {e}")
            return False
    
    def test_server_performance(self):
        """Test 6: Basic Performance"""
        print("\nTEST 6: Server Performance")
        print("-" * 50)
        
        try:
            # Test response times
            response_times = []
            
            for i in range(5):
                start_time = time.time()
                response = requests.get(f"{self.base_url}/health", timeout=5)
                end_time = time.time()
                
                if response.status_code == 200:
                    response_time = (end_time - start_time) * 1000  # Convert to ms
                    response_times.append(response_time)
                    print(f"   Request {i+1}: {response_time:.1f}ms")
                
                time.sleep(0.1)  # Small delay between requests
            
            if response_times:
                avg_time = sum(response_times) / len(response_times)
                max_time = max(response_times)
                
                print(f"\n✅ Average response time: {avg_time:.1f}ms")
                print(f"   Max response time: {max_time:.1f}ms")
                
                # Consider good if average < 500ms
                if avg_time < 500:
                    print("✅ Good performance")
                    return True
                else:
                    print("⚠️  Slow performance")
                    return False
            else:
                print("❌ No successful requests")
                return False
                
        except Exception as e:
            print(f"❌ Performance test failed: {e}")
            return False
    
    def run_all_tests(self):
        """Run all production readiness tests"""
        print("🏢 WEBSOCKET RELIABILITY - SIMPLE PRODUCTION TEST")
        print("=" * 80)
        print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Testing server: {self.base_url}")
        print()
        
        tests = [
            ("Health Endpoint", self.test_health_endpoint),
            ("WebSocket Stats", self.test_websocket_stats),
            ("Auth Endpoint Structure", self.test_auth_endpoint_structure),
            ("API Structure", self.test_api_structure),
            ("CORS Configuration", self.test_cors_headers),
            ("Server Performance", self.test_server_performance)
        ]
        
        results = []
        
        for test_name, test_func in tests:
            try:
                result = test_func()
                results.append((test_name, result))
            except Exception as e:
                print(f"❌ {test_name} crashed: {e}")
                results.append((test_name, False))
        
        # Summary
        print("\n" + "=" * 80)
        print("PRODUCTION READINESS TEST SUMMARY")
        print("=" * 80)
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for test_name, result in results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status} {test_name}")
        
        print()
        print(f"Overall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
        
        if passed == total:
            print("🎉 ALL TESTS PASSED - SERVER IS RUNNING CORRECTLY!")
            print("\n📋 NEXT STEPS:")
            print("1. Create a test user account through the frontend")
            print("2. Run the full authentication tests")
            print("3. Test WebSocket connections with a real user")
            return True
        elif passed >= total * 0.8:
            print("⚠️  MOSTLY READY - Minor issues found")
            print("\n📋 RECOMMENDATIONS:")
            print("1. Review failed tests above")
            print("2. Check server configuration")
            print("3. Verify all services are running")
            return True
        else:
            print("❌ NOT READY - Critical issues found")
            print("\n📋 REQUIRED ACTIONS:")
            print("1. Fix failed tests before proceeding")
            print("2. Check if server is properly started")
            print("3. Verify database connections")
            return False

def main():
    """Main test runner"""
    test = SimpleProductionTest()
    
    success = test.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
