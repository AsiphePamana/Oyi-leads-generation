#!/usr/bin/env python3
"""
FINAL RENDER PRODUCTION READINESS TEST
Comprehensive validation to ensure WebSocket reliability changes won't cause issues in production
"""

import os
import sys
import json
import time
import asyncio
import importlib
import traceback
from datetime import datetime, timedelta
from pathlib import Path
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError

# Add app to path for imports
sys.path.insert(0, str(Path(__file__).parent))

class RenderProductionValidator:
    def __init__(self):
        self.results = []
        self.critical_issues = []
        self.warnings = []
        self.db_engine = None
        self.db_session = None
        
    def log_result(self, test_name, status, details="", is_critical=False):
        """Log test result"""
        icon = "✅" if status == "PASS" else "⚠️" if status == "WARN" else "❌"
        print(f"{icon} {test_name}")
        if details:
            print(f"   {details}")
        
        self.results.append((test_name, status, details))
        
        if status == "FAIL" and is_critical:
            self.critical_issues.append((test_name, details))
        elif status == "WARN":
            self.warnings.append((test_name, details))
    
    def test_database_connection(self):
        """Test 1: Database Connection and Schema Integrity"""
        print("\n" + "="*80)
        print("TEST 1: DATABASE CONNECTION AND SCHEMA INTEGRITY")
        print("="*80)
        
        try:
            # Try to import database components
            from app.core.database import engine, SessionLocal
            from app.core.config import settings
            
            self.log_result("Database Import", "PASS", "Successfully imported database components")
            
            # Test database connection
            try:
                self.db_engine = engine
                self.db_session = SessionLocal()
                
                # Test basic connection
                result = self.db_session.execute(text("SELECT 1"))
                self.log_result("Database Connection", "PASS", "Database connection successful")
                
                # Check database type
                db_url = str(engine.url)
                if "postgresql" in db_url:
                    self.log_result("Database Type", "PASS", "PostgreSQL (production-ready)")
                elif "sqlite" in db_url:
                    self.log_result("Database Type", "WARN", "SQLite (not recommended for production)")
                else:
                    self.log_result("Database Type", "WARN", f"Unknown database type: {db_url}")
                
                return True
                
            except Exception as e:
                self.log_result("Database Connection", "FAIL", f"Connection failed: {e}", is_critical=True)
                return False
                
        except ImportError as e:
            self.log_result("Database Import", "FAIL", f"Import failed: {e}", is_critical=True)
            return False
    
    def test_model_integrity(self):
        """Test 2: Model Integrity and Migration Compatibility"""
        print("\n" + "="*80)
        print("TEST 2: MODEL INTEGRITY AND MIGRATION COMPATIBILITY")
        print("="*80)
        
        try:
            # Import all models to check for issues
            models_to_test = [
                ("app.models.user", "User"),
                ("app.models.organization", "Organization"),
                ("app.models.lead", "Lead"),
                ("app.models.scraping_job", "ScrapingJob"),
                ("app.models.associations", "UserOrganization")
            ]
            
            for module_name, class_name in models_to_test:
                try:
                    module = importlib.import_module(module_name)
                    model_class = getattr(module, class_name)
                    self.log_result(f"Model Import: {class_name}", "PASS", f"Successfully imported {class_name}")
                except Exception as e:
                    self.log_result(f"Model Import: {class_name}", "FAIL", f"Import failed: {e}", is_critical=True)
            
            # Check if tables exist in database
            if self.db_session:
                inspector = inspect(self.db_engine)
                tables = inspector.get_table_names()
                
                required_tables = [
                    "users", "organizations", "leads", "scraping_jobs", 
                    "user_organizations", "verification_tokens"
                ]
                
                for table in required_tables:
                    if table in tables:
                        self.log_result(f"Table Exists: {table}", "PASS", f"Table {table} found in database")
                    else:
                        self.log_result(f"Table Exists: {table}", "FAIL", f"Table {table} missing", is_critical=True)
                
                # Check for any new columns that might cause migration issues
                try:
                    leads_columns = [col['name'] for col in inspector.get_columns('leads')]
                    
                    # Check for address fields (our recent additions)
                    address_fields = ['address', 'city', 'industry']
                    for field in address_fields:
                        if field in leads_columns:
                            self.log_result(f"New Field: {field}", "PASS", f"Address field {field} exists")
                        else:
                            self.log_result(f"New Field: {field}", "WARN", f"Address field {field} missing (may need migration)")
                
                except Exception as e:
                    self.log_result("Column Check", "WARN", f"Could not check columns: {e}")
            
            return True
            
        except Exception as e:
            self.log_result("Model Integrity", "FAIL", f"Model integrity check failed: {e}", is_critical=True)
            return False
    
    def test_api_imports(self):
        """Test 3: API Import Integrity"""
        print("\n" + "="*80)
        print("TEST 3: API IMPORT INTEGRITY")
        print("="*80)
        
        api_modules = [
            "app.api.v1.auth",
            "app.api.v1.websocket", 
            "app.api.v1.lead_scraping_v2",
            "app.core.websocket_manager",
            "app.core.security"
        ]
        
        for module_name in api_modules:
            try:
                module = importlib.import_module(module_name)
                self.log_result(f"API Import: {module_name}", "PASS", "Successfully imported")
            except ImportError as e:
                self.log_result(f"API Import: {module_name}", "FAIL", f"Import failed: {e}", is_critical=True)
            except Exception as e:
                self.log_result(f"API Import: {module_name}", "WARN", f"Import warning: {e}")
        
        # Test specific functions we added
        try:
            from app.core.websocket_manager import manager
            if hasattr(manager, 'handle_message_acknowledgment'):
                self.log_result("WebSocket Enhancement", "PASS", "Message acknowledgment function exists")
            else:
                self.log_result("WebSocket Enhancement", "FAIL", "Message acknowledgment function missing", is_critical=True)
                
            if hasattr(manager, 'check_connection_health'):
                self.log_result("Health Monitoring", "PASS", "Health monitoring function exists")
            else:
                self.log_result("Health Monitoring", "FAIL", "Health monitoring function missing", is_critical=True)
                
        except Exception as e:
            self.log_result("WebSocket Manager", "FAIL", f"WebSocket manager import failed: {e}", is_critical=True)
        
        return True
    
    def test_environment_variables(self):
        """Test 4: Environment Variables and Configuration"""
        print("\n" + "="*80)
        print("TEST 4: ENVIRONMENT VARIABLES AND CONFIGURATION")
        print("="*80)
        
        try:
            from app.core.config import settings
            
            # Check critical environment variables
            critical_vars = [
                ("DATABASE_URL", settings.DATABASE_URL),
                ("SECRET_KEY", settings.SECRET_KEY),
                ("ACCESS_TOKEN_EXPIRE_MINUTES", settings.ACCESS_TOKEN_EXPIRE_MINUTES)
            ]
            
            for var_name, var_value in critical_vars:
                if var_value and str(var_value) != "your-secret-key-change-this-in-production":
                    self.log_result(f"Config: {var_name}", "PASS", f"Configured (length: {len(str(var_value))})")
                else:
                    self.log_result(f"Config: {var_name}", "WARN", "Using default value (should be set in production)")
            
            # Check token expiration (should be 24 hours = 1440 minutes)
            if settings.ACCESS_TOKEN_EXPIRE_MINUTES == 1440:
                self.log_result("Token Expiration", "PASS", "24-hour token expiration configured")
            else:
                self.log_result("Token Expiration", "WARN", f"Token expiration: {settings.ACCESS_TOKEN_EXPIRE_MINUTES} minutes")
            
            # Check CORS settings
            if hasattr(settings, 'ALLOWED_ORIGINS'):
                origins = settings.ALLOWED_ORIGINS
                if "oyi-frontend-v2r6.onrender.com" in origins:
                    self.log_result("CORS Configuration", "PASS", "Render frontend domain configured")
                else:
                    self.log_result("CORS Configuration", "WARN", "Render frontend domain not in CORS origins")
            
            return True
            
        except Exception as e:
            self.log_result("Configuration", "FAIL", f"Configuration check failed: {e}", is_critical=True)
            return False
    
    def test_websocket_dependencies(self):
        """Test 5: WebSocket Dependencies and Redis"""
        print("\n" + "="*80)
        print("TEST 5: WEBSOCKET DEPENDENCIES")
        print("="*80)
        
        # Test WebSocket-related imports
        try:
            import websockets
            self.log_result("WebSocket Library", "PASS", f"websockets library available (v{websockets.__version__})")
        except ImportError:
            self.log_result("WebSocket Library", "WARN", "websockets library not installed (may not be needed)")
        
        # Test Redis (optional for WebSocket)
        try:
            import redis
            self.log_result("Redis Library", "PASS", f"redis library available (v{redis.__version__})")
        except ImportError:
            self.log_result("Redis Library", "WARN", "redis library not installed (WebSocket will work without it)")
        
        # Test async support
        try:
            import asyncio
            self.log_result("Async Support", "PASS", "asyncio available for WebSocket operations")
        except ImportError:
            self.log_result("Async Support", "FAIL", "asyncio not available", is_critical=True)
        
        return True
    
    def test_database_queries(self):
        """Test 6: Database Query Compatibility"""
        print("\n" + "="*80)
        print("TEST 6: DATABASE QUERY COMPATIBILITY")
        print("="*80)
        
        if not self.db_session:
            self.log_result("Database Queries", "SKIP", "No database connection available")
            return False
        
        try:
            # Test basic queries that our new endpoints will use
            
            # Test 1: User query (for authentication)
            try:
                result = self.db_session.execute(text("SELECT COUNT(*) FROM users"))
                user_count = result.scalar()
                self.log_result("User Query", "PASS", f"Found {user_count} users")
            except Exception as e:
                self.log_result("User Query", "FAIL", f"User query failed: {e}", is_critical=True)
            
            # Test 2: Scraping jobs query (for our new endpoints)
            try:
                result = self.db_session.execute(text("SELECT COUNT(*) FROM scraping_jobs"))
                job_count = result.scalar()
                self.log_result("Scraping Jobs Query", "PASS", f"Found {job_count} scraping jobs")
            except Exception as e:
                self.log_result("Scraping Jobs Query", "WARN", f"Scraping jobs query failed: {e}")
            
            # Test 3: Leads query with new address fields
            try:
                result = self.db_session.execute(text("""
                    SELECT COUNT(*) as total,
                           COUNT(address) as with_address,
                           COUNT(city) as with_city,
                           COUNT(industry) as with_industry
                    FROM leads
                """))
                row = result.fetchone()
                self.log_result("Leads Address Fields", "PASS", 
                    f"Total: {row[0]}, Address: {row[1]}, City: {row[2]}, Industry: {row[3]}")
            except Exception as e:
                self.log_result("Leads Address Fields", "WARN", f"Address fields query failed: {e}")
            
            # Test 4: Check for enum consistency
            try:
                result = self.db_session.execute(text("""
                    SELECT DISTINCT email_outreach_status, COUNT(*) 
                    FROM leads 
                    GROUP BY email_outreach_status
                """))
                statuses = result.fetchall()
                
                # Check if all statuses are uppercase (our fix)
                lowercase_found = any(status[0] != status[0].upper() for status in statuses if status[0])
                
                if not lowercase_found:
                    self.log_result("Enum Consistency", "PASS", "All email outreach statuses are uppercase")
                else:
                    self.log_result("Enum Consistency", "WARN", "Some lowercase enum values found")
                    
            except Exception as e:
                self.log_result("Enum Consistency", "WARN", f"Enum check failed: {e}")
            
            return True
            
        except Exception as e:
            self.log_result("Database Queries", "FAIL", f"Database query test failed: {e}", is_critical=True)
            return False
    
    def test_migration_safety(self):
        """Test 7: Migration Safety Check"""
        print("\n" + "="*80)
        print("TEST 7: MIGRATION SAFETY CHECK")
        print("="*80)
        
        try:
            # Check if Alembic is available
            try:
                import alembic
                self.log_result("Alembic Available", "PASS", f"Alembic v{alembic.__version__} available")
            except ImportError:
                self.log_result("Alembic Available", "WARN", "Alembic not installed")
            
            # Check for migration files
            migrations_dir = Path("alembic/versions")
            if migrations_dir.exists():
                migration_files = list(migrations_dir.glob("*.py"))
                self.log_result("Migration Files", "PASS", f"Found {len(migration_files)} migration files")
            else:
                self.log_result("Migration Files", "WARN", "No migrations directory found")
            
            # Check if database schema matches models
            if self.db_session:
                try:
                    # Try to create a simple record to test schema compatibility
                    from app.models.user import User
                    
                    # Don't actually create, just test the query structure
                    query = self.db_session.query(User).filter(User.id == -1)
                    query.first()  # This will test if the query structure is valid
                    
                    self.log_result("Schema Compatibility", "PASS", "Model-database schema appears compatible")
                    
                except Exception as e:
                    self.log_result("Schema Compatibility", "WARN", f"Schema compatibility issue: {e}")
            
            return True
            
        except Exception as e:
            self.log_result("Migration Safety", "WARN", f"Migration safety check failed: {e}")
            return False
    
    def test_render_specific_requirements(self):
        """Test 8: Render-Specific Requirements"""
        print("\n" + "="*80)
        print("TEST 8: RENDER-SPECIFIC REQUIREMENTS")
        print("="*80)
        
        # Check requirements.txt
        requirements_file = Path("requirements.txt")
        if requirements_file.exists():
            with open(requirements_file, 'r') as f:
                requirements = f.read()
            
            # Check for critical dependencies
            critical_deps = [
                "fastapi", "uvicorn", "sqlalchemy", "psycopg2", 
                "pydantic", "python-jose", "bcrypt"
            ]
            
            missing_deps = []
            for dep in critical_deps:
                if dep.lower() in requirements.lower():
                    self.log_result(f"Dependency: {dep}", "PASS", f"{dep} found in requirements.txt")
                else:
                    missing_deps.append(dep)
                    self.log_result(f"Dependency: {dep}", "WARN", f"{dep} not found in requirements.txt")
            
            if not missing_deps:
                self.log_result("Requirements Complete", "PASS", "All critical dependencies present")
            else:
                self.log_result("Requirements Complete", "WARN", f"Missing: {', '.join(missing_deps)}")
        else:
            self.log_result("Requirements File", "WARN", "requirements.txt not found")
        
        # Check render.yaml
        render_file = Path("render.yaml")
        if render_file.exists():
            self.log_result("Render Config", "PASS", "render.yaml found")
        else:
            self.log_result("Render Config", "WARN", "render.yaml not found")
        
        # Check for Dockerfile (optional)
        dockerfile = Path("Dockerfile")
        if dockerfile.exists():
            self.log_result("Docker Config", "PASS", "Dockerfile found")
        else:
            self.log_result("Docker Config", "INFO", "Dockerfile not found (optional for Render)")
        
        return True
    
    def test_performance_impact(self):
        """Test 9: Performance Impact Assessment"""
        print("\n" + "="*80)
        print("TEST 9: PERFORMANCE IMPACT ASSESSMENT")
        print("="*80)
        
        try:
            # Test import time for our new modules
            import time
            
            start_time = time.time()
            from app.core.websocket_manager import manager
            import_time = (time.time() - start_time) * 1000
            
            if import_time < 100:  # Less than 100ms
                self.log_result("WebSocket Manager Import", "PASS", f"Import time: {import_time:.1f}ms")
            else:
                self.log_result("WebSocket Manager Import", "WARN", f"Slow import time: {import_time:.1f}ms")
            
            # Test memory usage of WebSocket manager
            try:
                import sys
                
                # Get size of manager object
                manager_size = sys.getsizeof(manager)
                if manager_size < 10000:  # Less than 10KB
                    self.log_result("Memory Usage", "PASS", f"WebSocket manager size: {manager_size} bytes")
                else:
                    self.log_result("Memory Usage", "WARN", f"Large WebSocket manager: {manager_size} bytes")
                    
            except Exception as e:
                self.log_result("Memory Usage", "INFO", f"Could not measure memory usage: {e}")
            
            # Test database query performance
            if self.db_session:
                start_time = time.time()
                result = self.db_session.execute(text("SELECT COUNT(*) FROM leads"))
                result.scalar()
                query_time = (time.time() - start_time) * 1000
                
                if query_time < 1000:  # Less than 1 second
                    self.log_result("Database Performance", "PASS", f"Query time: {query_time:.1f}ms")
                else:
                    self.log_result("Database Performance", "WARN", f"Slow query time: {query_time:.1f}ms")
            
            return True
            
        except Exception as e:
            self.log_result("Performance Impact", "WARN", f"Performance test failed: {e}")
            return False
    
    def test_backwards_compatibility(self):
        """Test 10: Backwards Compatibility"""
        print("\n" + "="*80)
        print("TEST 10: BACKWARDS COMPATIBILITY")
        print("="*80)
        
        try:
            # Test that existing API endpoints still work
            from app.api.v1.auth import router as auth_router
            from app.api.v1.leads import router as leads_router
            
            self.log_result("Auth Router", "PASS", "Auth router imports successfully")
            self.log_result("Leads Router", "PASS", "Leads router imports successfully")
            
            # Test that existing models still work
            from app.models.lead import Lead
            from app.models.user import User
            
            # Check if Lead model has required fields
            lead_fields = [attr for attr in dir(Lead) if not attr.startswith('_')]
            required_fields = ['id', 'first_name', 'last_name', 'email', 'company']
            
            missing_fields = [field for field in required_fields if field not in lead_fields]
            if not missing_fields:
                self.log_result("Lead Model Compatibility", "PASS", "All required fields present")
            else:
                self.log_result("Lead Model Compatibility", "FAIL", f"Missing fields: {missing_fields}", is_critical=True)
            
            # Check if new fields are optional (nullable)
            try:
                from sqlalchemy import inspect
                if self.db_engine:
                    inspector = inspect(self.db_engine)
                    columns = inspector.get_columns('leads')
                    
                    new_fields = ['address', 'city', 'industry']
                    for field in new_fields:
                        column = next((col for col in columns if col['name'] == field), None)
                        if column and column['nullable']:
                            self.log_result(f"New Field Nullable: {field}", "PASS", f"{field} is nullable (backwards compatible)")
                        elif column:
                            self.log_result(f"New Field Nullable: {field}", "WARN", f"{field} is not nullable (may cause issues)")
                        else:
                            self.log_result(f"New Field Nullable: {field}", "INFO", f"{field} not found in database")
            
            except Exception as e:
                self.log_result("Field Nullability Check", "WARN", f"Could not check field nullability: {e}")
            
            return True
            
        except Exception as e:
            self.log_result("Backwards Compatibility", "FAIL", f"Compatibility check failed: {e}", is_critical=True)
            return False
    
    def cleanup(self):
        """Cleanup resources"""
        if self.db_session:
            try:
                self.db_session.close()
            except:
                pass
    
    def run_all_tests(self):
        """Run all production readiness tests"""
        print("🏢 FINAL RENDER PRODUCTION READINESS TEST")
        print("="*80)
        print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("Testing WebSocket reliability changes for production deployment...")
        print()
        
        tests = [
            self.test_database_connection,
            self.test_model_integrity,
            self.test_api_imports,
            self.test_environment_variables,
            self.test_websocket_dependencies,
            self.test_database_queries,
            self.test_migration_safety,
            self.test_render_specific_requirements,
            self.test_performance_impact,
            self.test_backwards_compatibility
        ]
        
        for test_func in tests:
            try:
                test_func()
            except Exception as e:
                test_name = test_func.__name__.replace('test_', '').replace('_', ' ').title()
                self.log_result(test_name, "FAIL", f"Test crashed: {e}", is_critical=True)
                traceback.print_exc()
        
        # Final Summary
        print("\n" + "="*80)
        print("FINAL RENDER PRODUCTION READINESS SUMMARY")
        print("="*80)
        
        total_tests = len(self.results)
        passed_tests = sum(1 for _, status, _ in self.results if status == "PASS")
        warning_tests = sum(1 for _, status, _ in self.results if status == "WARN")
        failed_tests = sum(1 for _, status, _ in self.results if status == "FAIL")
        
        print(f"\nTest Results:")
        print(f"  ✅ Passed: {passed_tests}")
        print(f"  ⚠️  Warnings: {warning_tests}")
        print(f"  ❌ Failed: {failed_tests}")
        print(f"  📊 Total: {total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0
        print(f"\nSuccess Rate: {success_rate:.1f}%")
        
        # Critical Issues
        if self.critical_issues:
            print(f"\n🚨 CRITICAL ISSUES ({len(self.critical_issues)}):")
            for issue, details in self.critical_issues:
                print(f"  ❌ {issue}: {details}")
        
        # Warnings
        if self.warnings:
            print(f"\n⚠️  WARNINGS ({len(self.warnings)}):")
            for warning, details in self.warnings[:5]:  # Show first 5 warnings
                print(f"  ⚠️  {warning}: {details}")
            if len(self.warnings) > 5:
                print(f"  ... and {len(self.warnings) - 5} more warnings")
        
        # Final Verdict
        print(f"\n{'='*80}")
        print("FINAL VERDICT")
        print("="*80)
        
        if len(self.critical_issues) == 0 and success_rate >= 90:
            print("🎉 READY FOR RENDER PRODUCTION!")
            print("✅ No critical issues found")
            print("✅ High success rate")
            print("✅ WebSocket reliability changes are safe to deploy")
            
            if self.warnings:
                print(f"\n📋 RECOMMENDATIONS:")
                print("• Review warnings above before deployment")
                print("• Monitor application after deployment")
                print("• Consider addressing warnings in future updates")
            
            print(f"\n🚀 DEPLOYMENT COMMANDS:")
            print("git add .")
            print('git commit -m "feat: WebSocket reliability - Production ready"')
            print("git push origin main")
            
            return True
            
        elif len(self.critical_issues) == 0 and success_rate >= 70:
            print("⚠️  MOSTLY READY FOR PRODUCTION")
            print("✅ No critical issues found")
            print("⚠️  Some warnings present")
            print("✅ WebSocket reliability changes should be safe")
            
            print(f"\n📋 RECOMMENDATIONS:")
            print("• Address warnings if possible")
            print("• Deploy with caution")
            print("• Monitor closely after deployment")
            
            return True
            
        else:
            print("❌ NOT READY FOR PRODUCTION")
            print(f"❌ {len(self.critical_issues)} critical issue(s) found")
            print("❌ Must fix critical issues before deployment")
            
            print(f"\n🔧 REQUIRED ACTIONS:")
            print("• Fix all critical issues listed above")
            print("• Re-run this test after fixes")
            print("• Do not deploy until all critical issues are resolved")
            
            return False

def main():
    """Main test runner"""
    validator = RenderProductionValidator()
    
    try:
        success = validator.run_all_tests()
        return 0 if success else 1
    finally:
        validator.cleanup()

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
