#!/usr/bin/env python3
"""
Quick Validation Script for Pre-Production Testing
Automates key validation checks for session expiration fixes
"""

import requests
import json
import time
import sys
from datetime import datetime
from typing import Dict, Any, Optional

class QuickValidator:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api/v1"
        self.test_results = []
        self.auth_token = None
        
    def log_result(self, test_name: str, passed: bool, details: str = ""):
        """Log test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   {details}")
        
        self.test_results.append({
            "test": test_name,
            "passed": passed,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
    
    def test_health_check(self) -> bool:
        """Test basic health check"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.log_result("Health Check", True, f"Status: {data.get('status', 'unknown')}")
                return True
            else:
                self.log_result("Health Check", False, f"HTTP {response.status_code}")
                return False
        except Exception as e:
            self.log_result("Health Check", False, f"Connection error: {e}")
            return False
    
    def test_api_docs(self) -> bool:
        """Test API documentation access"""
        try:
            response = requests.get(f"{self.base_url}/docs", timeout=10)
            passed = response.status_code == 200
            self.log_result("API Documentation", passed, 
                          "Swagger UI accessible" if passed else f"HTTP {response.status_code}")
            return passed
        except Exception as e:
            self.log_result("API Documentation", False, f"Error: {e}")
            return False
    
    def test_authentication(self, email: str = "test@example.com", password: str = "testpassword") -> bool:
        """Test authentication system"""
        try:
            # Test login
            login_data = {"email": email, "password": password}
            response = requests.post(f"{self.api_url}/auth/login", 
                                   json=login_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.auth_token = data.get("access_token")
                if self.auth_token:
                    self.log_result("Authentication Login", True, "Token received")
                    return True
                else:
                    self.log_result("Authentication Login", False, "No token in response")
                    return False
            else:
                self.log_result("Authentication Login", False, 
                              f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Authentication Login", False, f"Error: {e}")
            return False
    
    def test_token_refresh(self) -> bool:
        """Test token refresh mechanism"""
        if not self.auth_token:
            self.log_result("Token Refresh", False, "No auth token available")
            return False
        
        try:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
            response = requests.get(f"{self.api_url}/auth/me", 
                                  headers=headers, timeout=10)
            
            if response.status_code == 200:
                new_token = response.headers.get('X-New-Token')
                cors_header = response.headers.get('Access-Control-Expose-Headers')
                
                if new_token:
                    self.log_result("Token Refresh", True, 
                                  f"New token received, CORS: {cors_header is not None}")
                    self.auth_token = new_token  # Update token
                    return True
                else:
                    self.log_result("Token Refresh", False, "No X-New-Token header")
                    return False
            else:
                self.log_result("Token Refresh", False, f"HTTP {response.status_code}")
                return False
                
        except Exception as e:
            self.log_result("Token Refresh", False, f"Error: {e}")
            return False
    
    def test_critical_endpoints(self) -> bool:
        """Test critical endpoints for token refresh"""
        if not self.auth_token:
            self.log_result("Critical Endpoints", False, "No auth token available")
            return False
        
        endpoints = [
            ("GET", "/scraping/quota", None),
            ("POST", "/scraping/google-places", {
                "business_type": "restaurant",
                "location": "New York",
                "max_results": 1
            })
        ]
        
        passed_count = 0
        
        for method, endpoint, data in endpoints:
            try:
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                
                if method == "GET":
                    response = requests.get(f"{self.api_url}{endpoint}", 
                                          headers=headers, timeout=10)
                else:
                    response = requests.post(f"{self.api_url}{endpoint}", 
                                           json=data, headers=headers, timeout=10)
                
                new_token = response.headers.get('X-New-Token')
                
                if response.status_code in [200, 201] and new_token:
                    self.log_result(f"Endpoint {endpoint}", True, "Token refresh working")
                    self.auth_token = new_token  # Update token
                    passed_count += 1
                else:
                    self.log_result(f"Endpoint {endpoint}", False, 
                                  f"HTTP {response.status_code}, Token refresh: {new_token is not None}")
                    
            except Exception as e:
                self.log_result(f"Endpoint {endpoint}", False, f"Error: {e}")
        
        overall_passed = passed_count == len(endpoints)
        self.log_result("Critical Endpoints Overall", overall_passed, 
                       f"{passed_count}/{len(endpoints)} endpoints working")
        return overall_passed
    
    def test_websocket_basic(self) -> bool:
        """Basic WebSocket connectivity test"""
        try:
            import websockets
            import asyncio
            
            async def test_ws():
                if not self.auth_token:
                    return False, "No auth token available"
                
                ws_url = f"{self.base_url.replace('http', 'ws')}/api/v1/ws/123?token={self.auth_token}"
                
                try:
                    async with websockets.connect(ws_url, timeout=5) as websocket:
                        message = await asyncio.wait_for(websocket.recv(), timeout=3)
                        data = json.loads(message)
                        
                        if data.get("type") == "connection_established":
                            return True, "Connection established successfully"
                        else:
                            return False, f"Unexpected message: {data}"
                            
                except websockets.exceptions.ConnectionClosedError as e:
                    return False, f"Connection closed: {e}"
                except asyncio.TimeoutError:
                    return False, "Connection timeout"
            
            # Run async test
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            passed, details = loop.run_until_complete(test_ws())
            loop.close()
            
            self.log_result("WebSocket Basic", passed, details)
            return passed
            
        except ImportError:
            self.log_result("WebSocket Basic", False, "websockets library not available")
            return False
        except Exception as e:
            self.log_result("WebSocket Basic", False, f"Error: {e}")
            return False
    
    def test_session_keepalive_simulation(self) -> bool:
        """Simulate session keepalive"""
        if not self.auth_token:
            self.log_result("Session Keepalive", False, "No auth token available")
            return False
        
        try:
            print("   Running 5 keepalive calls over 30 seconds...")
            successful_calls = 0
            
            for i in range(5):
                headers = {"Authorization": f"Bearer {self.auth_token}"}
                response = requests.get(f"{self.api_url}/auth/me", 
                                      headers=headers, timeout=10)
                
                if response.status_code == 200:
                    new_token = response.headers.get('X-New-Token')
                    if new_token:
                        self.auth_token = new_token
                        successful_calls += 1
                        print(f"   Keepalive {i+1}/5: ✅")
                    else:
                        print(f"   Keepalive {i+1}/5: ❌ No token refresh")
                else:
                    print(f"   Keepalive {i+1}/5: ❌ HTTP {response.status_code}")
                
                if i < 4:  # Don't sleep after last iteration
                    time.sleep(6)  # 6 seconds between calls
            
            passed = successful_calls == 5
            self.log_result("Session Keepalive", passed, 
                           f"{successful_calls}/5 keepalive calls successful")
            return passed
            
        except Exception as e:
            self.log_result("Session Keepalive", False, f"Error: {e}")
            return False
    
    def run_all_tests(self, email: str = None, password: str = None) -> Dict[str, Any]:
        """Run all validation tests"""
        
        print("🧪 QUICK VALIDATION SCRIPT - SESSION EXPIRATION FIXES")
        print("=" * 60)
        print(f"Testing against: {self.base_url}")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Phase 1: Basic connectivity
        print("📋 PHASE 1: BASIC CONNECTIVITY")
        health_ok = self.test_health_check()
        docs_ok = self.test_api_docs()
        
        if not health_ok:
            print("\n❌ CRITICAL: Health check failed - backend not responding")
            return self.generate_report()
        
        # Phase 2: Authentication
        print("\n🔐 PHASE 2: AUTHENTICATION")
        if email and password:
            auth_ok = self.test_authentication(email, password)
        else:
            print("⚠️ Skipping authentication tests - no credentials provided")
            auth_ok = False
        
        # Phase 3: Session fixes (only if authenticated)
        if auth_ok:
            print("\n🔄 PHASE 3: SESSION EXPIRATION FIXES")
            self.test_token_refresh()
            self.test_critical_endpoints()
            self.test_websocket_basic()
            self.test_session_keepalive_simulation()
        else:
            print("\n⚠️ Skipping session fix tests - authentication required")
        
        return self.generate_report()
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate final test report"""
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["passed"])
        
        print("\n" + "=" * 60)
        print("📊 VALIDATION REPORT")
        print("=" * 60)
        
        print(f"\n✅ Passed: {passed_tests}/{total_tests}")
        print(f"❌ Failed: {total_tests - passed_tests}/{total_tests}")
        print(f"📈 Success Rate: {passed_tests/total_tests*100:.1f}%")
        
        print(f"\n📋 DETAILED RESULTS:")
        for result in self.test_results:
            status = "✅" if result["passed"] else "❌"
            print(f"{status} {result['test']}")
            if result["details"]:
                print(f"   {result['details']}")
        
        # Overall verdict
        print(f"\n🎯 VERDICT:")
        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED! Ready for production deployment.")
            verdict = "READY"
        elif passed_tests >= total_tests * 0.8:
            print("✅ MOSTLY READY! Minor issues detected.")
            verdict = "MOSTLY_READY"
        else:
            print("❌ NOT READY! Critical issues found.")
            verdict = "NOT_READY"
        
        return {
            "verdict": verdict,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "success_rate": passed_tests/total_tests*100,
            "results": self.test_results,
            "timestamp": datetime.now().isoformat()
        }

def main():
    """Main function"""
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Quick validation for session expiration fixes")
    parser.add_argument("--url", default="http://localhost:8000", help="Backend URL")
    parser.add_argument("--email", help="Test user email")
    parser.add_argument("--password", help="Test user password")
    
    args = parser.parse_args()
    
    validator = QuickValidator(args.url)
    report = validator.run_all_tests(args.email, args.password)
    
    # Exit with appropriate code
    exit_code = 0 if report["verdict"] == "READY" else 1
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
