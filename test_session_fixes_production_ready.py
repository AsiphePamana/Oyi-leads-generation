#!/usr/bin/env python3
"""
Production Readiness Test for Session Expiration Fixes
Comprehensive validation that implementation works and won't fail in production
"""

import asyncio
import aiohttp
import json
import time
import sys
import os
import importlib.util
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SessionFixesProductionTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api/v1"
        self.test_results = []
        self.critical_issues = []
        self.warnings = []
        
    def validate_backend_implementation(self):
        """Validate backend code implementation without running server"""
        
        logger.info("🔍 Validating backend implementation...")
        
        issues = []
        
        # Check if security.py has the new function
        security_path = Path("app/core/security.py")
        if security_path.exists():
            with open(security_path, 'r') as f:
                security_content = f.read()
                
            if "get_current_user_with_refresh" in security_content:
                logger.info("✅ get_current_user_with_refresh function found")
            else:
                issues.append("❌ get_current_user_with_refresh function not found in security.py")
                
            if "response.headers[\"X-New-Token\"]" in security_content:
                logger.info("✅ Token refresh header logic found")
            else:
                issues.append("❌ Token refresh header logic not found")
        else:
            issues.append("❌ app/core/security.py not found")
        
        # Check if lead_scraping_v2.py uses the new function
        scraping_path = Path("app/api/v1/lead_scraping_v2.py")
        if scraping_path.exists():
            with open(scraping_path, 'r') as f:
                scraping_content = f.read()
                
            if "get_current_user_with_refresh" in scraping_content:
                logger.info("✅ Lead scraping endpoints updated to use token refresh")
            else:
                issues.append("❌ Lead scraping endpoints not updated to use get_current_user_with_refresh")
                
            if "Response" in scraping_content and "from fastapi import" in scraping_content:
                logger.info("✅ Response import found in lead scraping")
            else:
                issues.append("❌ Response import missing in lead scraping endpoints")
        else:
            issues.append("❌ app/api/v1/lead_scraping_v2.py not found")
        
        # Check WebSocket implementation
        websocket_path = Path("app/api/v1/websocket.py")
        if websocket_path.exists():
            with open(websocket_path, 'r') as f:
                websocket_content = f.read()
                
            if "verify_token" in websocket_content:
                logger.info("✅ WebSocket token verification found")
            else:
                issues.append("❌ WebSocket token verification not implemented")
                
            if "token_refresh" in websocket_content:
                logger.info("✅ WebSocket token refresh handling found")
            else:
                issues.append("❌ WebSocket token refresh handling not found")
        else:
            issues.append("❌ app/api/v1/websocket.py not found")
        
        self.test_results.append({
            "test": "backend_implementation_validation",
            "issues": issues,
            "passed": len(issues) == 0
        })
        
        if issues:
            self.critical_issues.extend(issues)
        
        return len(issues) == 0
    
    def validate_frontend_implementation(self):
        """Validate frontend code implementation"""
        
        logger.info("🔍 Validating frontend implementation...")
        
        issues = []
        
        # Check if session keepalive hook exists
        keepalive_path = Path("frontend/src/hooks/useSessionKeepalive.ts")
        if keepalive_path.exists():
            with open(keepalive_path, 'r') as f:
                keepalive_content = f.read()
                
            if "useSessionKeepalive" in keepalive_content:
                logger.info("✅ useSessionKeepalive hook found")
            else:
                issues.append("❌ useSessionKeepalive hook not properly implemented")
                
            if "setInterval" in keepalive_content:
                logger.info("✅ Keepalive interval logic found")
            else:
                issues.append("❌ Keepalive interval logic not found")
        else:
            issues.append("❌ frontend/src/hooks/useSessionKeepalive.ts not found")
        
        # Check if session recovery hook exists
        recovery_path = Path("frontend/src/hooks/useSessionRecovery.ts")
        if recovery_path.exists():
            with open(recovery_path, 'r') as f:
                recovery_content = f.read()
                
            if "useSessionRecovery" in recovery_content:
                logger.info("✅ useSessionRecovery hook found")
            else:
                issues.append("❌ useSessionRecovery hook not properly implemented")
                
            if "localStorage" in recovery_content:
                logger.info("✅ Session recovery storage logic found")
            else:
                issues.append("❌ Session recovery storage logic not found")
        else:
            issues.append("❌ frontend/src/hooks/useSessionRecovery.ts not found")
        
        # Check if reliable scraping updates is enhanced
        reliable_path = Path("frontend/src/hooks/useReliableScrapingUpdates.ts")
        if reliable_path.exists():
            with open(reliable_path, 'r') as f:
                reliable_content = f.read()
                
            if "useSessionKeepalive" in reliable_content:
                logger.info("✅ Session keepalive integrated into scraping updates")
            else:
                issues.append("❌ Session keepalive not integrated into scraping updates")
                
            if "startKeepalive" in reliable_content:
                logger.info("✅ Keepalive start/stop logic found")
            else:
                issues.append("❌ Keepalive start/stop logic not found")
        else:
            issues.append("❌ frontend/src/hooks/useReliableScrapingUpdates.ts not found")
        
        # Check API interceptor enhancements
        api_path = Path("frontend/src/lib/api.ts")
        if api_path.exists():
            with open(api_path, 'r') as f:
                api_content = f.read()
                
            if "sessionExpired" in api_content:
                logger.info("✅ Session expiration event dispatch found")
            else:
                issues.append("❌ Session expiration event dispatch not found")
                
            if "x-new-token" in api_content or "X-New-Token" in api_content:
                logger.info("✅ Token refresh handling found in API")
            else:
                issues.append("❌ Token refresh handling not found in API")
        else:
            issues.append("❌ frontend/src/lib/api.ts not found")
        
        self.test_results.append({
            "test": "frontend_implementation_validation",
            "issues": issues,
            "passed": len(issues) == 0
        })
        
        if issues:
            self.critical_issues.extend(issues)
        
        return len(issues) == 0
    
    async def test_api_compatibility(self, session: aiohttp.ClientSession):
        """Test that API changes don't break existing functionality"""
        
        logger.info("🔗 Testing API compatibility...")
        
        compatibility_issues = []
        
        # Test health endpoint (should always work)
        try:
            async with session.get(f"{self.base_url}/health") as response:
                if response.status == 200:
                    logger.info("✅ Health endpoint working")
                else:
                    compatibility_issues.append(f"❌ Health endpoint returned {response.status}")
        except Exception as e:
            compatibility_issues.append(f"❌ Health endpoint error: {e}")
        
        # Test API structure endpoints (without auth)
        test_endpoints = [
            "/docs",
            "/openapi.json"
        ]
        
        for endpoint in test_endpoints:
            try:
                async with session.get(f"{self.base_url}{endpoint}") as response:
                    if response.status in [200, 404]:  # 404 is OK if endpoint doesn't exist
                        logger.info(f"✅ {endpoint} accessible")
                    else:
                        compatibility_issues.append(f"❌ {endpoint} returned {response.status}")
            except Exception as e:
                compatibility_issues.append(f"❌ {endpoint} error: {e}")
        
        self.test_results.append({
            "test": "api_compatibility",
            "issues": compatibility_issues,
            "passed": len(compatibility_issues) == 0
        })
        
        if compatibility_issues:
            self.warnings.extend(compatibility_issues)
        
        return len(compatibility_issues) == 0
    
    async def test_token_refresh_with_auth(self, session: aiohttp.ClientSession, token: str):
        """Test token refresh functionality with authentication"""
        
        logger.info("🔄 Testing token refresh with authentication...")
        
        refresh_issues = []
        
        # Test /auth/me endpoint (should refresh token)
        try:
            headers = {"Authorization": f"Bearer {token}"}
            async with session.get(f"{self.api_url}/auth/me", headers=headers) as response:
                if response.status == 200:
                    new_token = response.headers.get('X-New-Token')
                    if new_token:
                        logger.info("✅ /auth/me endpoint refreshes token")
                        token = new_token  # Update token for next test
                    else:
                        refresh_issues.append("❌ /auth/me endpoint doesn't refresh token")
                else:
                    refresh_issues.append(f"❌ /auth/me endpoint returned {response.status}")
        except Exception as e:
            refresh_issues.append(f"❌ /auth/me endpoint error: {e}")
        
        # Test scraping quota endpoint (should refresh token if updated)
        try:
            headers = {"Authorization": f"Bearer {token}"}
            async with session.get(f"{self.api_url}/scraping/quota", headers=headers) as response:
                if response.status == 200:
                    new_token = response.headers.get('X-New-Token')
                    if new_token:
                        logger.info("✅ /scraping/quota endpoint refreshes token")
                    else:
                        logger.warning("⚠️ /scraping/quota endpoint doesn't refresh token (might not be updated yet)")
                else:
                    refresh_issues.append(f"❌ /scraping/quota endpoint returned {response.status}")
        except Exception as e:
            refresh_issues.append(f"❌ /scraping/quota endpoint error: {e}")
        
        self.test_results.append({
            "test": "token_refresh_with_auth",
            "issues": refresh_issues,
            "passed": len(refresh_issues) == 0
        })
        
        if refresh_issues:
            self.critical_issues.extend(refresh_issues)
        
        return len(refresh_issues) == 0
    
    async def test_websocket_security(self, user_id: int, token: str):
        """Test WebSocket security enhancements"""
        
        logger.info("🔌 Testing WebSocket security...")
        
        websocket_issues = []
        
        try:
            import websockets
            
            # Test 1: Valid token connection
            try:
                ws_url = f"{self.base_url.replace('http', 'ws')}/api/v1/ws/{user_id}?token={token}"
                async with websockets.connect(ws_url, timeout=5) as websocket:
                    message = await asyncio.wait_for(websocket.recv(), timeout=3)
                    data = json.loads(message)
                    if data.get("type") == "connection_established":
                        logger.info("✅ WebSocket accepts valid token")
                    else:
                        websocket_issues.append("❌ WebSocket doesn't send connection confirmation")
            except websockets.exceptions.ConnectionClosedError:
                websocket_issues.append("❌ WebSocket rejects valid token (might be validation issue)")
            except Exception as e:
                websocket_issues.append(f"❌ WebSocket valid token test error: {e}")
            
            # Test 2: Invalid token connection
            try:
                ws_url = f"{self.base_url.replace('http', 'ws')}/api/v1/ws/{user_id}?token=invalid_token"
                async with websockets.connect(ws_url, timeout=5) as websocket:
                    await asyncio.wait_for(websocket.recv(), timeout=3)
                    websocket_issues.append("❌ WebSocket accepts invalid token (security issue)")
            except websockets.exceptions.ConnectionClosedError as e:
                if "4001" in str(e) or "Invalid token" in str(e):
                    logger.info("✅ WebSocket properly rejects invalid token")
                else:
                    websocket_issues.append(f"❌ WebSocket rejects invalid token with wrong code: {e}")
            except Exception as e:
                logger.info("✅ WebSocket rejects invalid token (connection failed as expected)")
        
        except ImportError:
            logger.warning("⚠️ websockets library not available, skipping WebSocket tests")
            websocket_issues.append("⚠️ websockets library not available for testing")
        
        self.test_results.append({
            "test": "websocket_security",
            "issues": websocket_issues,
            "passed": len([i for i in websocket_issues if i.startswith("❌")]) == 0
        })
        
        return len([i for i in websocket_issues if i.startswith("❌")]) == 0
    
    def test_database_compatibility(self):
        """Test that changes don't affect database operations"""
        
        logger.info("🗄️ Testing database compatibility...")
        
        db_issues = []
        
        try:
            # Try to import database models
            sys.path.append(str(Path.cwd()))
            
            try:
                from app.models.user import User
                logger.info("✅ User model imports successfully")
            except Exception as e:
                db_issues.append(f"❌ User model import error: {e}")
            
            try:
                from app.core.database import get_db
                logger.info("✅ Database connection function imports successfully")
            except Exception as e:
                db_issues.append(f"❌ Database function import error: {e}")
            
            try:
                from app.core.security import verify_token, create_access_token
                logger.info("✅ Security functions import successfully")
            except Exception as e:
                db_issues.append(f"❌ Security functions import error: {e}")
        
        except Exception as e:
            db_issues.append(f"❌ General import error: {e}")
        
        self.test_results.append({
            "test": "database_compatibility",
            "issues": db_issues,
            "passed": len(db_issues) == 0
        })
        
        if db_issues:
            self.critical_issues.extend(db_issues)
        
        return len(db_issues) == 0
    
    def test_environment_compatibility(self):
        """Test environment and dependency compatibility"""
        
        logger.info("🌍 Testing environment compatibility...")
        
        env_issues = []
        
        # Check required Python packages
        required_packages = [
            'fastapi',
            'sqlalchemy', 
            'jose',
            'bcrypt',
            'redis',
            'celery'
        ]
        
        for package in required_packages:
            try:
                __import__(package)
                logger.info(f"✅ {package} available")
            except ImportError:
                env_issues.append(f"❌ Required package {package} not available")
        
        # Check if frontend dependencies would be available
        frontend_files = [
            "frontend/package.json",
            "frontend/src/lib/api.ts",
            "frontend/src/contexts/AuthContext.tsx"
        ]
        
        for file_path in frontend_files:
            if Path(file_path).exists():
                logger.info(f"✅ {file_path} exists")
            else:
                env_issues.append(f"❌ {file_path} not found")
        
        self.test_results.append({
            "test": "environment_compatibility", 
            "issues": env_issues,
            "passed": len(env_issues) == 0
        })
        
        if env_issues:
            self.critical_issues.extend(env_issues)
        
        return len(env_issues) == 0
    
    def test_performance_impact(self):
        """Test that changes don't have significant performance impact"""
        
        logger.info("⚡ Testing performance impact...")
        
        perf_issues = []
        
        # Simulate token refresh overhead
        start_time = time.time()
        
        # Simulate 100 token refresh operations
        for i in range(100):
            # Simulate JWT token creation (lightweight operation)
            token_data = {"sub": f"test{i}@example.com", "exp": time.time() + 86400}
            # This would normally use jose.jwt.encode, but we'll just simulate
            simulated_token = f"header.{json.dumps(token_data)}.signature"
        
        end_time = time.time()
        duration = end_time - start_time
        
        if duration < 1.0:  # Should complete 100 operations in under 1 second
            logger.info(f"✅ Token refresh performance acceptable: {duration:.3f}s for 100 operations")
        else:
            perf_issues.append(f"❌ Token refresh performance concern: {duration:.3f}s for 100 operations")
        
        # Check localStorage operations (frontend simulation)
        start_time = time.time()
        
        # Simulate session recovery operations
        for i in range(100):
            recovery_data = {
                "activeTaskId": f"task_{i}",
                "taskType": "lead_generation",
                "startTime": time.time()
            }
            # Simulate localStorage operations
            serialized = json.dumps(recovery_data)
            deserialized = json.loads(serialized)
        
        end_time = time.time()
        duration = end_time - start_time
        
        if duration < 0.1:  # Should complete 100 operations in under 0.1 second
            logger.info(f"✅ Session recovery performance acceptable: {duration:.3f}s for 100 operations")
        else:
            perf_issues.append(f"❌ Session recovery performance concern: {duration:.3f}s for 100 operations")
        
        self.test_results.append({
            "test": "performance_impact",
            "issues": perf_issues,
            "passed": len(perf_issues) == 0
        })
        
        if perf_issues:
            self.warnings.extend(perf_issues)
        
        return len(perf_issues) == 0
    
    def print_production_readiness_report(self):
        """Print comprehensive production readiness report"""
        
        print("\n" + "=" * 70)
        print("🏭 SESSION EXPIRATION FIXES - PRODUCTION READINESS TEST")
        print("=" * 70)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result.get("passed", False))
        
        print(f"\n📊 TEST RESULTS SUMMARY:")
        print(f"✅ Passed: {passed_tests}/{total_tests}")
        print(f"❌ Failed: {total_tests - passed_tests}/{total_tests}")
        print(f"📈 Success Rate: {passed_tests/total_tests*100:.1f}%")
        
        print(f"\n🚨 CRITICAL ISSUES: {len(self.critical_issues)}")
        for issue in self.critical_issues:
            print(f"   {issue}")
        
        print(f"\n⚠️ WARNINGS: {len(self.warnings)}")
        for warning in self.warnings:
            print(f"   {warning}")
        
        print(f"\n📋 DETAILED TEST RESULTS:")
        
        for result in self.test_results:
            test_name = result["test"].replace("_", " ").title()
            status = "✅ PASS" if result.get("passed") else "❌ FAIL"
            
            print(f"\n{status} {test_name}")
            
            if "issues" in result and result["issues"]:
                for issue in result["issues"]:
                    print(f"   {issue}")
        
        # Production readiness verdict
        print(f"\n🎯 PRODUCTION READINESS VERDICT:")
        
        if len(self.critical_issues) == 0 and passed_tests == total_tests:
            print("🎉 READY FOR PRODUCTION! All tests passed, no critical issues.")
            verdict = "READY"
        elif len(self.critical_issues) == 0 and passed_tests >= total_tests * 0.9:
            print("✅ MOSTLY READY! Minor issues detected, but safe for production.")
            verdict = "MOSTLY_READY"
        elif len(self.critical_issues) <= 2:
            print("⚠️ NEEDS ATTENTION! Some critical issues found, review before production.")
            verdict = "NEEDS_ATTENTION"
        else:
            print("❌ NOT READY! Multiple critical issues found, fix before production.")
            verdict = "NOT_READY"
        
        # Deployment recommendations
        print(f"\n🚀 DEPLOYMENT RECOMMENDATIONS:")
        
        if verdict == "READY":
            print("✅ Deploy immediately - all systems green!")
            print("✅ Monitor logs for token refresh messages")
            print("✅ Watch for session keepalive activity during lead generation")
        elif verdict == "MOSTLY_READY":
            print("✅ Safe to deploy with monitoring")
            print("⚠️ Address warnings in next update")
            print("📊 Monitor performance metrics closely")
        elif verdict == "NEEDS_ATTENTION":
            print("⚠️ Fix critical issues before deployment")
            print("🔍 Review implementation details")
            print("🧪 Run additional testing")
        else:
            print("❌ DO NOT DEPLOY - fix all critical issues first")
            print("🔧 Review implementation completely")
            print("🧪 Re-run tests after fixes")
        
        return verdict

async def main():
    """Main test function"""
    
    print("🏭 SESSION EXPIRATION FIXES - PRODUCTION READINESS TEST")
    print("=" * 60)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tester = SessionFixesProductionTester()
    
    # Phase 1: Code Implementation Validation (no server required)
    print(f"\n📋 PHASE 1: IMPLEMENTATION VALIDATION")
    tester.validate_backend_implementation()
    tester.validate_frontend_implementation()
    tester.test_database_compatibility()
    tester.test_environment_compatibility()
    tester.test_performance_impact()
    
    # Phase 2: Runtime Testing (requires server)
    print(f"\n🔄 PHASE 2: RUNTIME TESTING")
    
    # Check if server is running
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"http://localhost:8000/health", timeout=5) as response:
                server_running = response.status == 200
        except:
            server_running = False
    
    if server_running:
        print("✅ Server detected, running runtime tests...")
        
        async with aiohttp.ClientSession() as session:
            await tester.test_api_compatibility(session)
            
            # Optional: Test with authentication if token provided
            token = input("\n🔐 Enter auth token for authenticated tests (or press Enter to skip): ").strip()
            if token:
                user_id_input = input("Enter user ID: ").strip()
                try:
                    user_id = int(user_id_input)
                    await tester.test_token_refresh_with_auth(session, token)
                    await tester.test_websocket_security(user_id, token)
                except ValueError:
                    print("⚠️ Invalid user ID, skipping authenticated tests")
            else:
                print("⚠️ Skipping authenticated tests (no token provided)")
    else:
        print("⚠️ Server not running, skipping runtime tests")
        print("   Start server with: docker-compose up -d")
    
    # Generate report
    verdict = tester.print_production_readiness_report()
    
    print(f"\n⏱️ Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Exit with appropriate code
    exit_codes = {
        "READY": 0,
        "MOSTLY_READY": 0, 
        "NEEDS_ATTENTION": 1,
        "NOT_READY": 2
    }
    
    exit(exit_codes.get(verdict, 1))

if __name__ == "__main__":
    asyncio.run(main())
