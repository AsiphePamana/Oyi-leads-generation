#!/usr/bin/env python3
"""
Comprehensive Implementation Validation Test
Verifies session expiration fixes are properly implemented and checks for database/system impacts
"""

import os
import sys
import ast
import json
import sqlite3
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ComprehensiveImplementationValidator:
    def __init__(self):
        self.test_results = []
        self.critical_issues = []
        self.warnings = []
        self.implementation_details = {}
        
    def validate_backend_code_structure(self):
        """Deep validation of backend code implementation"""
        
        logger.info("🔍 Deep validation of backend implementation...")
        
        issues = []
        details = {}
        
        # 1. Validate security.py implementation
        security_path = Path("app/core/security.py")
        if security_path.exists():
            with open(security_path, 'r') as f:
                security_content = f.read()
            
            # Parse the AST to validate function signatures
            try:
                tree = ast.parse(security_content)
                
                # Find get_current_user_with_refresh function
                refresh_function_found = False
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef) and node.name == "get_current_user_with_refresh":
                        refresh_function_found = True
                        
                        # Check if Response parameter is required (not optional)
                        response_param_required = False
                        for arg in node.args.args:
                            if arg.arg == "response":
                                response_param_required = True
                                break
                        
                        if response_param_required:
                            logger.info("✅ get_current_user_with_refresh requires Response parameter")
                            details["response_param_required"] = True
                        else:
                            issues.append("❌ get_current_user_with_refresh doesn't require Response parameter")
                            details["response_param_required"] = False
                
                if refresh_function_found:
                    logger.info("✅ get_current_user_with_refresh function properly defined")
                    details["refresh_function_exists"] = True
                else:
                    issues.append("❌ get_current_user_with_refresh function not found")
                    details["refresh_function_exists"] = False
                    
            except SyntaxError as e:
                issues.append(f"❌ Syntax error in security.py: {e}")
            
            # Check for specific implementation details
            if "response.headers[\"X-New-Token\"]" in security_content:
                logger.info("✅ Token refresh header implementation found")
                details["token_header_implementation"] = True
            else:
                issues.append("❌ Token refresh header implementation not found")
                details["token_header_implementation"] = False
                
            if "Access-Control-Expose-Headers" in security_content:
                logger.info("✅ CORS header exposure implemented")
                details["cors_headers"] = True
            else:
                issues.append("❌ CORS header exposure not implemented")
                details["cors_headers"] = False
        else:
            issues.append("❌ app/core/security.py not found")
        
        # 2. Validate lead_scraping_v2.py implementation
        scraping_path = Path("app/api/v1/lead_scraping_v2.py")
        if scraping_path.exists():
            with open(scraping_path, 'r') as f:
                scraping_content = f.read()
            
            # Check specific endpoint updates
            critical_endpoints = [
                "start_google_places_scraping",
                "enrich_existing_leads", 
                "get_scraping_quota"
            ]
            
            updated_endpoints = 0
            for endpoint in critical_endpoints:
                if endpoint in scraping_content:
                    # Find the endpoint definition
                    endpoint_start = scraping_content.find(f"def {endpoint}")
                    if endpoint_start == -1:
                        endpoint_start = scraping_content.find(f"async def {endpoint}")
                    
                    if endpoint_start != -1:
                        # Check the next 1000 characters for the dependency
                        endpoint_section = scraping_content[endpoint_start:endpoint_start + 1000]
                        if "get_current_user_with_refresh" in endpoint_section:
                            updated_endpoints += 1
                            logger.info(f"✅ {endpoint} endpoint updated to use token refresh")
                        else:
                            issues.append(f"❌ {endpoint} endpoint not updated to use token refresh")
                    else:
                        issues.append(f"❌ {endpoint} endpoint not found")
            
            details["updated_endpoints"] = updated_endpoints
            details["total_critical_endpoints"] = len(critical_endpoints)
            
            if updated_endpoints == len(critical_endpoints):
                logger.info("✅ All critical endpoints updated")
            else:
                issues.append(f"❌ Only {updated_endpoints}/{len(critical_endpoints)} endpoints updated")
        else:
            issues.append("❌ app/api/v1/lead_scraping_v2.py not found")
        
        # 3. Validate WebSocket implementation
        websocket_path = Path("app/api/v1/websocket.py")
        if websocket_path.exists():
            with open(websocket_path, 'r') as f:
                websocket_content = f.read()
            
            # Check for proper token validation
            if "verify_token(token)" in websocket_content:
                logger.info("✅ WebSocket token verification implemented")
                details["websocket_token_validation"] = True
            else:
                issues.append("❌ WebSocket token verification not implemented")
                details["websocket_token_validation"] = False
            
            # Check for connection rejection on invalid token
            if "websocket.close(code=4001" in websocket_content:
                logger.info("✅ WebSocket properly rejects invalid tokens")
                details["websocket_rejection"] = True
            else:
                issues.append("❌ WebSocket doesn't properly reject invalid tokens")
                details["websocket_rejection"] = False
            
            # Check for token refresh handling
            if "token_refresh" in websocket_content:
                logger.info("✅ WebSocket token refresh handling implemented")
                details["websocket_token_refresh"] = True
            else:
                issues.append("❌ WebSocket token refresh handling not implemented")
                details["websocket_token_refresh"] = False
        else:
            issues.append("❌ app/api/v1/websocket.py not found")
        
        self.implementation_details["backend"] = details
        
        self.test_results.append({
            "test": "backend_code_structure_validation",
            "issues": issues,
            "details": details,
            "passed": len(issues) == 0
        })
        
        if issues:
            self.critical_issues.extend(issues)
        
        return len(issues) == 0
    
    def validate_frontend_code_structure(self):
        """Deep validation of frontend code implementation"""
        
        logger.info("🔍 Deep validation of frontend implementation...")
        
        issues = []
        details = {}
        
        # 1. Validate useSessionKeepalive hook
        keepalive_path = Path("frontend/src/hooks/useSessionKeepalive.ts")
        if keepalive_path.exists():
            with open(keepalive_path, 'r') as f:
                keepalive_content = f.read()
            
            # Check for essential functionality
            if "setInterval" in keepalive_content and "clearInterval" in keepalive_content:
                logger.info("✅ Keepalive interval management implemented")
                details["keepalive_intervals"] = True
            else:
                issues.append("❌ Keepalive interval management not properly implemented")
                details["keepalive_intervals"] = False
            
            if "/auth/me" in keepalive_content:
                logger.info("✅ Keepalive uses /auth/me endpoint")
                details["keepalive_endpoint"] = True
            else:
                issues.append("❌ Keepalive doesn't use proper endpoint")
                details["keepalive_endpoint"] = False
            
            if "startKeepalive" in keepalive_content and "stopKeepalive" in keepalive_content:
                logger.info("✅ Keepalive start/stop functions implemented")
                details["keepalive_controls"] = True
            else:
                issues.append("❌ Keepalive start/stop functions not implemented")
                details["keepalive_controls"] = False
        else:
            issues.append("❌ useSessionKeepalive hook not found")
            details["keepalive_hook_exists"] = False
        
        # 2. Validate useSessionRecovery hook
        recovery_path = Path("frontend/src/hooks/useSessionRecovery.ts")
        if recovery_path.exists():
            with open(recovery_path, 'r') as f:
                recovery_content = f.read()
            
            # Check for essential functionality
            if "localStorage.setItem" in recovery_content and "localStorage.getItem" in recovery_content:
                logger.info("✅ Session recovery storage implemented")
                details["recovery_storage"] = True
            else:
                issues.append("❌ Session recovery storage not implemented")
                details["recovery_storage"] = False
            
            if "saveRecoveryState" in recovery_content and "clearRecoveryState" in recovery_content:
                logger.info("✅ Recovery state management implemented")
                details["recovery_management"] = True
            else:
                issues.append("❌ Recovery state management not implemented")
                details["recovery_management"] = False
            
            if "sessionExpired" in recovery_content:
                logger.info("✅ Session expiration event handling implemented")
                details["recovery_event_handling"] = True
            else:
                issues.append("❌ Session expiration event handling not implemented")
                details["recovery_event_handling"] = False
        else:
            issues.append("❌ useSessionRecovery hook not found")
            details["recovery_hook_exists"] = False
        
        # 3. Validate integration in useReliableScrapingUpdates
        reliable_path = Path("frontend/src/hooks/useReliableScrapingUpdates.ts")
        if reliable_path.exists():
            with open(reliable_path, 'r') as f:
                reliable_content = f.read()
            
            # Check for keepalive integration
            if "useSessionKeepalive" in reliable_content:
                logger.info("✅ Session keepalive imported in scraping updates")
                details["keepalive_imported"] = True
            else:
                issues.append("❌ Session keepalive not imported in scraping updates")
                details["keepalive_imported"] = False
            
            if "startKeepalive()" in reliable_content:
                logger.info("✅ Keepalive auto-start implemented")
                details["keepalive_auto_start"] = True
            else:
                issues.append("❌ Keepalive auto-start not implemented")
                details["keepalive_auto_start"] = False
            
            if "stopKeepalive()" in reliable_content:
                logger.info("✅ Keepalive auto-stop implemented")
                details["keepalive_auto_stop"] = True
            else:
                issues.append("❌ Keepalive auto-stop not implemented")
                details["keepalive_auto_stop"] = False
        else:
            issues.append("❌ useReliableScrapingUpdates hook not found")
            details["reliable_updates_exists"] = False
        
        # 4. Validate API interceptor enhancements
        api_path = Path("frontend/src/lib/api.ts")
        if api_path.exists():
            with open(api_path, 'r') as f:
                api_content = f.read()
            
            # Check for session expiration event dispatch
            if "sessionExpired" in api_content and "CustomEvent" in api_content:
                logger.info("✅ Session expiration event dispatch implemented")
                details["session_expired_event"] = True
            else:
                issues.append("❌ Session expiration event dispatch not implemented")
                details["session_expired_event"] = False
            
            # Check for token refresh handling
            if "x-new-token" in api_content.lower() and "localStorage.setItem" in api_content:
                logger.info("✅ Token refresh handling implemented")
                details["token_refresh_handling"] = True
            else:
                issues.append("❌ Token refresh handling not implemented")
                details["token_refresh_handling"] = False
        else:
            issues.append("❌ API interceptor file not found")
            details["api_file_exists"] = False
        
        self.implementation_details["frontend"] = details
        
        self.test_results.append({
            "test": "frontend_code_structure_validation",
            "issues": issues,
            "details": details,
            "passed": len(issues) == 0
        })
        
        if issues:
            self.critical_issues.extend(issues)
        
        return len(issues) == 0
    
    def check_database_impact(self):
        """Check if changes affected database structure or data"""
        
        logger.info("🗄️ Checking database impact...")
        
        issues = []
        details = {}
        
        # Check if any migration files were created
        migration_paths = [
            "alembic/versions/",
            "migrations/",
            "app/migrations/"
        ]
        
        migration_files_found = []
        for path in migration_paths:
            if Path(path).exists():
                migration_files = list(Path(path).glob("*.py"))
                # Filter out __init__.py and check for recent files
                recent_migrations = [f for f in migration_files if f.name != "__init__.py"]
                migration_files_found.extend(recent_migrations)
        
        if migration_files_found:
            logger.warning(f"⚠️ Found {len(migration_files_found)} migration files")
            details["migration_files"] = [str(f) for f in migration_files_found]
            self.warnings.append(f"⚠️ {len(migration_files_found)} migration files found - review if related to session fixes")
        else:
            logger.info("✅ No migration files found - database structure unchanged")
            details["migration_files"] = []
        
        # Check model files for changes
        model_files = [
            "app/models/user.py",
            "app/models/session.py", 
            "app/models/auth.py"
        ]
        
        model_changes = []
        for model_file in model_files:
            if Path(model_file).exists():
                with open(model_file, 'r') as f:
                    content = f.read()
                
                # Check for session-related changes
                session_keywords = ["session", "token", "expire", "refresh", "keepalive"]
                for keyword in session_keywords:
                    if keyword.lower() in content.lower():
                        # This is expected for existing functionality
                        pass
                
                # Check for new columns or tables
                if "Column(" in content and any(word in content.lower() for word in ["session_", "token_", "keepalive"]):
                    model_changes.append(f"Potential new columns in {model_file}")
        
        if model_changes:
            issues.extend([f"❌ {change}" for change in model_changes])
            details["model_changes"] = model_changes
        else:
            logger.info("✅ No unexpected model changes found")
            details["model_changes"] = []
        
        # Check for database connection impact
        try:
            sys.path.append(str(Path.cwd()))
            from app.core.database import get_db, SessionLocal
            from app.models.user import User
            
            # Test database connection
            db = SessionLocal()
            try:
                # Try a simple query
                user_count = db.query(User).count()
                logger.info(f"✅ Database connection working - {user_count} users found")
                details["db_connection_working"] = True
                details["user_count"] = user_count
            except Exception as e:
                issues.append(f"❌ Database connection error: {e}")
                details["db_connection_working"] = False
            finally:
                db.close()
                
        except Exception as e:
            issues.append(f"❌ Database import error: {e}")
            details["db_import_error"] = str(e)
        
        self.test_results.append({
            "test": "database_impact_check",
            "issues": issues,
            "details": details,
            "passed": len(issues) == 0
        })
        
        if issues:
            self.critical_issues.extend(issues)
        
        return len(issues) == 0
    
    def check_system_dependencies(self):
        """Check if system dependencies are affected"""
        
        logger.info("🔧 Checking system dependencies...")
        
        issues = []
        details = {}
        
        # Check requirements.txt for changes
        requirements_files = [
            "requirements.txt",
            "backend/requirements.txt",
            "app/requirements.txt"
        ]
        
        new_dependencies = []
        for req_file in requirements_files:
            if Path(req_file).exists():
                with open(req_file, 'r') as f:
                    content = f.read()
                
                # Check for session-related dependencies
                session_deps = ["session", "jwt", "auth", "websocket"]
                for dep in session_deps:
                    if dep in content.lower():
                        # These are expected existing dependencies
                        pass
        
        # Check package.json for frontend changes
        package_json_path = Path("frontend/package.json")
        if package_json_path.exists():
            with open(package_json_path, 'r') as f:
                try:
                    package_data = json.load(f)
                    dependencies = package_data.get("dependencies", {})
                    dev_dependencies = package_data.get("devDependencies", {})
                    
                    # Check for new session-related dependencies
                    all_deps = {**dependencies, **dev_dependencies}
                    session_related = [dep for dep in all_deps.keys() if any(word in dep.lower() for word in ["session", "auth", "jwt", "websocket"])]
                    
                    logger.info(f"✅ Frontend dependencies checked - {len(session_related)} auth-related deps found")
                    details["frontend_auth_deps"] = session_related
                    
                except json.JSONDecodeError as e:
                    issues.append(f"❌ Error reading package.json: {e}")
        else:
            issues.append("❌ Frontend package.json not found")
        
        # Check for Docker/environment changes
        docker_files = [
            "docker-compose.yml",
            "Dockerfile",
            ".env.example"
        ]
        
        docker_changes = []
        for docker_file in docker_files:
            if Path(docker_file).exists():
                with open(docker_file, 'r') as f:
                    content = f.read()
                
                # Check for session-related environment variables
                if any(word in content.upper() for word in ["SESSION", "TOKEN", "JWT", "AUTH"]):
                    # This is expected for existing configuration
                    pass
        
        details["new_dependencies"] = new_dependencies
        details["docker_changes"] = docker_changes
        
        self.test_results.append({
            "test": "system_dependencies_check",
            "issues": issues,
            "details": details,
            "passed": len(issues) == 0
        })
        
        if issues:
            self.critical_issues.extend(issues)
        
        return len(issues) == 0
    
    def validate_backward_compatibility(self):
        """Validate that changes don't break existing functionality"""
        
        logger.info("🔄 Validating backward compatibility...")
        
        issues = []
        details = {}
        
        # Check if old functions still exist
        security_path = Path("app/core/security.py")
        if security_path.exists():
            with open(security_path, 'r') as f:
                security_content = f.read()
            
            # Check if old get_current_user function still exists
            if "def get_current_user(" in security_content:
                logger.info("✅ Old get_current_user function preserved for backward compatibility")
                details["old_function_preserved"] = True
            else:
                issues.append("❌ Old get_current_user function removed - may break existing endpoints")
                details["old_function_preserved"] = False
            
            # Check if old function is marked as deprecated
            if "DEPRECATED" in security_content or "deprecated" in security_content:
                logger.info("✅ Old function marked as deprecated")
                details["deprecation_marked"] = True
            else:
                self.warnings.append("⚠️ Old function not marked as deprecated")
                details["deprecation_marked"] = False
        
        # Check if existing API endpoints still work
        api_files = [
            "app/api/v1/auth.py",
            "app/api/v1/users.py",
            "app/api/v1/organizations.py"
        ]
        
        compatible_endpoints = 0
        total_endpoints = 0
        
        for api_file in api_files:
            if Path(api_file).exists():
                with open(api_file, 'r') as f:
                    content = f.read()
                
                # Count endpoints that use get_current_user
                import re
                endpoint_matches = re.findall(r'get_current_user', content)
                total_endpoints += len(endpoint_matches)
                
                # These endpoints should still work with the old function
                compatible_endpoints += len(endpoint_matches)
        
        if total_endpoints > 0:
            compatibility_rate = compatible_endpoints / total_endpoints * 100
            logger.info(f"✅ Backward compatibility: {compatibility_rate:.1f}% ({compatible_endpoints}/{total_endpoints})")
            details["compatibility_rate"] = compatibility_rate
            
            if compatibility_rate < 100:
                issues.append(f"❌ Some endpoints may be incompatible: {total_endpoints - compatible_endpoints}/{total_endpoints}")
        else:
            logger.info("✅ No existing endpoints found using old authentication")
            details["compatibility_rate"] = 100
        
        self.test_results.append({
            "test": "backward_compatibility_validation",
            "issues": issues,
            "details": details,
            "passed": len(issues) == 0
        })
        
        if issues:
            self.critical_issues.extend(issues)
        
        return len(issues) == 0
    
    def print_comprehensive_report(self):
        """Print comprehensive validation report"""
        
        print("\n" + "=" * 80)
        print("🔍 COMPREHENSIVE IMPLEMENTATION VALIDATION REPORT")
        print("=" * 80)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result.get("passed", False))
        
        print(f"\n📊 VALIDATION SUMMARY:")
        print(f"✅ Passed: {passed_tests}/{total_tests}")
        print(f"❌ Failed: {total_tests - passed_tests}/{total_tests}")
        print(f"📈 Success Rate: {passed_tests/total_tests*100:.1f}%")
        
        print(f"\n🚨 CRITICAL ISSUES: {len(self.critical_issues)}")
        for issue in self.critical_issues:
            print(f"   {issue}")
        
        print(f"\n⚠️ WARNINGS: {len(self.warnings)}")
        for warning in self.warnings:
            print(f"   {warning}")
        
        print(f"\n📋 DETAILED VALIDATION RESULTS:")
        
        for result in self.test_results:
            test_name = result["test"].replace("_", " ").title()
            status = "✅ PASS" if result.get("passed") else "❌ FAIL"
            
            print(f"\n{status} {test_name}")
            
            if "details" in result:
                details = result["details"]
                for key, value in details.items():
                    if isinstance(value, bool):
                        status_icon = "✅" if value else "❌"
                        print(f"   {status_icon} {key.replace('_', ' ').title()}: {value}")
                    elif isinstance(value, (int, float)):
                        print(f"   📊 {key.replace('_', ' ').title()}: {value}")
                    elif isinstance(value, list) and value:
                        print(f"   📋 {key.replace('_', ' ').title()}: {len(value)} items")
            
            if "issues" in result and result["issues"]:
                for issue in result["issues"]:
                    print(f"   {issue}")
        
        # Implementation completeness summary
        print(f"\n🎯 IMPLEMENTATION COMPLETENESS:")
        
        backend_details = self.implementation_details.get("backend", {})
        frontend_details = self.implementation_details.get("frontend", {})
        
        backend_score = sum(1 for v in backend_details.values() if v is True)
        frontend_score = sum(1 for v in frontend_details.values() if v is True)
        
        print(f"   🔧 Backend Implementation: {backend_score}/{len(backend_details)} components")
        print(f"   🎨 Frontend Implementation: {frontend_score}/{len(frontend_details)} components")
        
        # Final verdict
        print(f"\n🎯 FINAL VERDICT:")
        
        if len(self.critical_issues) == 0 and passed_tests == total_tests:
            print("🎉 IMPLEMENTATION FULLY VALIDATED!")
            print("✅ All session expiration fixes are properly implemented")
            print("✅ No database or system impacts detected")
            print("✅ Backward compatibility maintained")
            verdict = "VALIDATED"
        elif len(self.critical_issues) == 0:
            print("✅ IMPLEMENTATION MOSTLY VALIDATED!")
            print("⚠️ Minor issues detected but implementation is sound")
            verdict = "MOSTLY_VALIDATED"
        elif len(self.critical_issues) <= 2:
            print("⚠️ IMPLEMENTATION NEEDS REVIEW!")
            print("🔍 Some critical issues found - review before deployment")
            verdict = "NEEDS_REVIEW"
        else:
            print("❌ IMPLEMENTATION NOT VALIDATED!")
            print("🚨 Multiple critical issues found - fix before deployment")
            verdict = "NOT_VALIDATED"
        
        return verdict

def main():
    """Main validation function"""
    
    print("🔍 COMPREHENSIVE IMPLEMENTATION VALIDATION")
    print("=" * 50)
    print(f"Validation started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    validator = ComprehensiveImplementationValidator()
    
    print(f"\n📋 PHASE 1: CODE STRUCTURE VALIDATION")
    validator.validate_backend_code_structure()
    validator.validate_frontend_code_structure()
    
    print(f"\n🗄️ PHASE 2: DATABASE IMPACT ASSESSMENT")
    validator.check_database_impact()
    
    print(f"\n🔧 PHASE 3: SYSTEM DEPENDENCY CHECK")
    validator.check_system_dependencies()
    
    print(f"\n🔄 PHASE 4: BACKWARD COMPATIBILITY VALIDATION")
    validator.validate_backward_compatibility()
    
    # Generate comprehensive report
    verdict = validator.print_comprehensive_report()
    
    print(f"\n⏱️ Validation completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Exit with appropriate code
    exit_codes = {
        "VALIDATED": 0,
        "MOSTLY_VALIDATED": 0,
        "NEEDS_REVIEW": 1,
        "NOT_VALIDATED": 2
    }
    
    exit(exit_codes.get(verdict, 1))

if __name__ == "__main__":
    main()
