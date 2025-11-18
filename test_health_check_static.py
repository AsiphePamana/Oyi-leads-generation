#!/usr/bin/env python3
"""
Static Health Check and Production Readiness Test
Tests that can run without a live server
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class StaticHealthTester:
    def __init__(self):
        self.test_results = []
        self.critical_issues = []
        self.warnings = []
        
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
        
        if not passed:
            self.critical_issues.append(f"❌ {test_name}: {details}")
    
    def test_health_endpoint_implementation(self) -> bool:
        """Test if health endpoint is properly implemented"""
        
        # Check if main.py has health endpoint
        main_files = [
            "app/main.py",
            "main.py"
        ]
        
        health_endpoint_found = False
        
        for main_file in main_files:
            if Path(main_file).exists():
                with open(main_file, 'r') as f:
                    content = f.read()
                
                if "/health" in content or "health" in content.lower():
                    health_endpoint_found = True
                    break
        
        # Check for dedicated health module
        health_files = [
            "app/api/health.py",
            "app/health.py",
            "health.py"
        ]
        
        for health_file in health_files:
            if Path(health_file).exists():
                health_endpoint_found = True
                break
        
        self.log_result("Health Endpoint Implementation", health_endpoint_found,
                       "Health endpoint found in codebase" if health_endpoint_found else "No health endpoint found")
        return health_endpoint_found
    
    def test_database_configuration(self) -> bool:
        """Test database configuration for production"""
        
        issues = []
        
        # Check environment files
        env_files = [".env", ".env.app", ".env.production"]
        env_found = False
        
        for env_file in env_files:
            if Path(env_file).exists():
                env_found = True
                with open(env_file, 'r') as f:
                    content = f.read()
                
                # Check for database configuration
                if "DATABASE_URL" not in content and "POSTGRES" not in content:
                    issues.append("No database configuration found")
                
                # Check for Redis configuration
                if "REDIS_URL" not in content and "REDIS" not in content:
                    issues.append("No Redis configuration found")
                
                # Check for JWT configuration
                if "SECRET_KEY" not in content:
                    issues.append("No JWT secret key configuration")
                
                break
        
        if not env_found:
            issues.append("No environment configuration file found")
        
        # Check database models
        model_files = list(Path("app/models").glob("*.py")) if Path("app/models").exists() else []
        if not model_files:
            issues.append("No database models found")
        
        passed = len(issues) == 0
        details = "Database configuration OK" if passed else f"Issues: {', '.join(issues)}"
        
        self.log_result("Database Configuration", passed, details)
        return passed
    
    def test_user_isolation_implementation(self) -> bool:
        """Test user isolation implementation in code"""
        
        issues = []
        
        # Check authentication implementation
        auth_files = [
            "app/core/security.py",
            "app/auth.py",
            "app/core/auth.py"
        ]
        
        auth_found = False
        for auth_file in auth_files:
            if Path(auth_file).exists():
                auth_found = True
                with open(auth_file, 'r') as f:
                    content = f.read()
                
                # Check for user authentication
                if "get_current_user" not in content:
                    issues.append("No user authentication function found")
                
                # Check for JWT token handling
                if "jwt" not in content.lower() and "token" not in content.lower():
                    issues.append("No JWT token handling found")
                
                break
        
        if not auth_found:
            issues.append("No authentication module found")
        
        # Check API endpoints for user dependencies
        api_files = list(Path("app/api").rglob("*.py")) if Path("app/api").exists() else []
        user_protected_endpoints = 0
        
        for api_file in api_files:
            with open(api_file, 'r') as f:
                content = f.read()
            
            if "get_current_user" in content or "Depends(" in content:
                user_protected_endpoints += 1
        
        if user_protected_endpoints == 0:
            issues.append("No user-protected API endpoints found")
        
        # Check for organization/team isolation
        model_files = list(Path("app/models").glob("*.py")) if Path("app/models").exists() else []
        isolation_fields = []
        
        for model_file in model_files:
            with open(model_file, 'r') as f:
                content = f.read()
            
            if "user_id" in content or "owner_id" in content or "organization_id" in content:
                isolation_fields.append(model_file.name)
        
        if not isolation_fields:
            issues.append("No user isolation fields found in models")
        
        passed = len(issues) == 0
        details = f"User isolation OK, {user_protected_endpoints} protected endpoints" if passed else f"Issues: {', '.join(issues)}"
        
        self.log_result("User Isolation Implementation", passed, details)
        return passed
    
    def test_session_fixes_integration(self) -> bool:
        """Test session expiration fixes integration"""
        
        issues = []
        
        # Check backend session fixes
        security_file = Path("app/core/security.py")
        if security_file.exists():
            with open(security_file, 'r') as f:
                content = f.read()
            
            if "get_current_user_with_refresh" not in content:
                issues.append("Session refresh function not found")
            
            if "X-New-Token" not in content:
                issues.append("Token refresh header not implemented")
        else:
            issues.append("Security module not found")
        
        # Check frontend session fixes
        frontend_hooks = [
            "frontend/src/hooks/useSessionKeepalive.ts",
            "frontend/src/hooks/useSessionRecovery.ts"
        ]
        
        for hook_file in frontend_hooks:
            if not Path(hook_file).exists():
                issues.append(f"Frontend hook {Path(hook_file).name} not found")
        
        # Check API integration
        api_file = Path("frontend/src/lib/api.ts")
        if api_file.exists():
            with open(api_file, 'r') as f:
                content = f.read()
            
            if "x-new-token" not in content.lower():
                issues.append("Frontend token refresh handling not found")
            
            if "sessionExpired" not in content:
                issues.append("Session expiration event handling not found")
        else:
            issues.append("Frontend API module not found")
        
        passed = len(issues) == 0
        details = "Session fixes integrated" if passed else f"Issues: {', '.join(issues)}"
        
        self.log_result("Session Fixes Integration", passed, details)
        return passed
    
    def test_production_configuration(self) -> bool:
        """Test production configuration readiness"""
        
        issues = []
        
        # Check Docker configuration
        docker_files = ["Dockerfile", "docker-compose.yml"]
        docker_found = any(Path(f).exists() for f in docker_files)
        
        if not docker_found:
            issues.append("No Docker configuration found")
        
        # Check requirements
        req_files = ["requirements.txt", "pyproject.toml", "Pipfile"]
        req_found = any(Path(f).exists() for f in req_files)
        
        if not req_found:
            issues.append("No requirements file found")
        
        # Check frontend build configuration
        frontend_configs = [
            "frontend/package.json",
            "frontend/vite.config.ts",
            "frontend/webpack.config.js"
        ]
        
        frontend_config_found = any(Path(f).exists() for f in frontend_configs)
        
        if not frontend_config_found:
            issues.append("No frontend build configuration found")
        
        # Check environment template
        env_examples = [".env.example", ".env.template", "env.example"]
        env_example_found = any(Path(f).exists() for f in env_examples)
        
        if not env_example_found:
            self.warnings.append("No environment template found")
        
        passed = len(issues) == 0
        details = "Production configuration ready" if passed else f"Issues: {', '.join(issues)}"
        
        self.log_result("Production Configuration", passed, details)
        return passed
    
    def test_concurrent_safety_patterns(self) -> bool:
        """Test code patterns for concurrent safety"""
        
        issues = []
        safe_patterns = 0
        
        # Check for database session management
        db_files = list(Path("app").rglob("*.py"))
        session_management_found = False
        
        for db_file in db_files:
            try:
                with open(db_file, 'r') as f:
                    content = f.read()
                
                if "Session" in content and ("finally:" in content or "with " in content):
                    session_management_found = True
                    safe_patterns += 1
                    break
            except:
                continue
        
        if not session_management_found:
            issues.append("No proper database session management found")
        
        # Check for async/await patterns
        async_patterns = 0
        for py_file in db_files:
            try:
                with open(py_file, 'r') as f:
                    content = f.read()
                
                if "async def" in content:
                    async_patterns += 1
            except:
                continue
        
        if async_patterns == 0:
            issues.append("No async patterns found for concurrency")
        else:
            safe_patterns += 1
        
        # Check for proper error handling
        error_handling_patterns = 0
        for py_file in db_files:
            try:
                with open(py_file, 'r') as f:
                    content = f.read()
                
                if "try:" in content and "except" in content:
                    error_handling_patterns += 1
            except:
                continue
        
        if error_handling_patterns > 0:
            safe_patterns += 1
        else:
            issues.append("Limited error handling patterns found")
        
        passed = len(issues) == 0 and safe_patterns >= 2
        details = f"{safe_patterns} concurrent safety patterns found" if passed else f"Issues: {', '.join(issues)}"
        
        self.log_result("Concurrent Safety Patterns", passed, details)
        return passed
    
    def test_logging_and_monitoring(self) -> bool:
        """Test logging and monitoring configuration"""
        
        issues = []
        
        # Check for logging configuration
        logging_found = False
        config_files = [
            "app/core/config.py",
            "app/config.py", 
            "config.py",
            "logging.conf"
        ]
        
        for config_file in config_files:
            if Path(config_file).exists():
                with open(config_file, 'r') as f:
                    content = f.read()
                
                if "logging" in content.lower() or "LOG_LEVEL" in content:
                    logging_found = True
                    break
        
        if not logging_found:
            issues.append("No logging configuration found")
        
        # Check for monitoring endpoints
        monitoring_endpoints = []
        py_files = list(Path("app").rglob("*.py"))
        
        for py_file in py_files:
            try:
                with open(py_file, 'r') as f:
                    content = f.read()
                
                if "/metrics" in content or "/status" in content or "/health" in content:
                    monitoring_endpoints.append(py_file.name)
            except:
                continue
        
        if not monitoring_endpoints:
            issues.append("No monitoring endpoints found")
        
        passed = len(issues) == 0
        details = f"Logging and monitoring configured, {len(monitoring_endpoints)} endpoints" if passed else f"Issues: {', '.join(issues)}"
        
        self.log_result("Logging and Monitoring", passed, details)
        return passed
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate final test report"""
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["passed"])
        
        print("\n" + "=" * 70)
        print("🏥 STATIC HEALTH CHECK & PRODUCTION READINESS REPORT")
        print("=" * 70)
        
        print(f"\n📊 TEST SUMMARY:")
        print(f"✅ Passed: {passed_tests}/{total_tests}")
        print(f"❌ Failed: {total_tests - passed_tests}/{total_tests}")
        print(f"📈 Success Rate: {passed_tests/total_tests*100:.1f}%")
        
        if self.critical_issues:
            print(f"\n🚨 CRITICAL ISSUES: {len(self.critical_issues)}")
            for issue in self.critical_issues:
                print(f"   {issue}")
        
        if self.warnings:
            print(f"\n⚠️ WARNINGS: {len(self.warnings)}")
            for warning in self.warnings:
                print(f"   {warning}")
        
        print(f"\n📋 DETAILED TEST RESULTS:")
        
        for result in self.test_results:
            status = "✅" if result["passed"] else "❌"
            print(f"{status} {result['test']}")
            if result["details"]:
                print(f"   {result['details']}")
        
        # Final verdict
        print(f"\n🎯 FINAL VERDICT:")
        if len(self.critical_issues) == 0 and passed_tests == total_tests:
            print("🎉 ALL STATIC TESTS PASSED! Code ready for production deployment.")
            verdict = "READY"
        elif len(self.critical_issues) == 0 and passed_tests >= total_tests * 0.8:
            print("✅ MOSTLY READY! Minor configuration issues detected.")
            verdict = "MOSTLY_READY"
        elif len(self.critical_issues) <= 2:
            print("⚠️ NEEDS ATTENTION! Some critical issues found in configuration.")
            verdict = "NEEDS_ATTENTION"
        else:
            print("❌ NOT READY! Multiple critical issues found.")
            verdict = "NOT_READY"
        
        return {
            "verdict": verdict,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "success_rate": passed_tests/total_tests*100,
            "critical_issues": len(self.critical_issues),
            "warnings": len(self.warnings),
            "results": self.test_results,
            "timestamp": datetime.now().isoformat()
        }

def main():
    """Main test function"""
    
    print("🏥 STATIC HEALTH CHECK & PRODUCTION READINESS TEST")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tester = StaticHealthTester()
    
    print(f"\n🏥 PHASE 1: HEALTH ENDPOINT VALIDATION")
    tester.test_health_endpoint_implementation()
    
    print(f"\n🗄️ PHASE 2: DATABASE & CONFIGURATION")
    tester.test_database_configuration()
    tester.test_production_configuration()
    
    print(f"\n👥 PHASE 3: USER ISOLATION & SECURITY")
    tester.test_user_isolation_implementation()
    tester.test_session_fixes_integration()
    
    print(f"\n🚀 PHASE 4: CONCURRENCY & MONITORING")
    tester.test_concurrent_safety_patterns()
    tester.test_logging_and_monitoring()
    
    # Generate report
    report = tester.generate_report()
    
    print(f"\n⏱️ Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Exit with appropriate code
    exit_codes = {
        "READY": 0,
        "MOSTLY_READY": 0,
        "NEEDS_ATTENTION": 1,
        "NOT_READY": 2
    }
    
    sys.exit(exit_codes.get(report["verdict"], 1))

if __name__ == "__main__":
    main()
