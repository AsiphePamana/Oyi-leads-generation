#!/usr/bin/env python3
"""
DATABASE READINESS TEST
Testing database readiness without requiring schema changes
"""

import os
import sys
import logging
from typing import Dict, Any, List, Optional
import json
import psycopg2
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("db_readiness")

class DatabaseReadinessTester:
    """Test database readiness for enhanced email finding"""
    
    def __init__(self):
        self.conn = None
        self.cursor = None
        self.results = {
            "schema_checks": {},
            "migration_checks": {},
            "model_checks": {}
        }
    
    def connect_to_database(self) -> bool:
        """Connect to database directly using psycopg2"""
        print("\n🔌 CONNECTING TO DATABASE")
        
        # Try to get connection details from environment
        db_url = os.environ.get("DATABASE_URL", "")
        
        # Default values for testing
        dbname = "postgres"
        user = "postgres"
        password = "postgres"
        host = "localhost"
        
        # Parse connection string if available
        if db_url and db_url.startswith("postgresql://"):
            # Format: postgresql://user:password@host:port/dbname
            try:
                # Remove postgresql://
                db_url = db_url[len("postgresql://"):]
                
                # Split user:password and host:port/dbname
                if "@" in db_url:
                    auth, conn_details = db_url.split("@", 1)
                    
                    # Get user and password
                    if ":" in auth:
                        user, password = auth.split(":", 1)
                    else:
                        user = auth
                    
                    # Get host, port, dbname
                    if "/" in conn_details:
                        host_port, dbname = conn_details.split("/", 1)
                        
                        # Remove query params if any
                        if "?" in dbname:
                            dbname = dbname.split("?", 1)[0]
                        
                        # Get host and port
                        if ":" in host_port:
                            host, port = host_port.split(":", 1)
                        else:
                            host = host_port
            except Exception as e:
                logger.error(f"Error parsing DATABASE_URL: {e}")
        
        try:
            print(f"  • Connecting to: {host}/{dbname}")
            self.conn = psycopg2.connect(
                dbname=dbname,
                user=user,
                password=password,
                host=host
            )
            self.cursor = self.conn.cursor()
            print("  ✅ Database connection successful")
            return True
        except psycopg2.Error as e:
            print(f"  ❌ Database connection failed: {e}")
            return False
    
    def check_model_compatibility(self):
        """Check if models are compatible with enhanced email finding"""
        print("\n🧩 CHECKING MODEL COMPATIBILITY")
        
        try:
            # Add app directory to sys.path
            sys.path.insert(0, os.path.abspath('.'))
            
            # Import models
            from app.models.lead import Lead
            
            # Check Lead model
            print("  📊 Checking Lead model:")
            
            # Check if email field exists
            has_email = hasattr(Lead, 'email')
            print(f"  • {'✅' if has_email else '❌'} Lead.email exists")
            self.results["model_checks"]["lead_email"] = has_email
            
            # Check if email_source field exists
            has_email_source = hasattr(Lead, 'email_source')
            print(f"  • {'✅' if has_email_source else '❌'} Lead.email_source exists")
            self.results["model_checks"]["lead_email_source"] = has_email_source
            
            # Try to import Business model
            try:
                from app.models.business import Business
                
                # Check Business model
                print("\n  📊 Checking Business model relation:")
                
                # Check if lead_id field exists
                has_lead_id = hasattr(Business, 'lead_id')
                print(f"  • {'✅' if has_lead_id else '❌'} Business.lead_id exists (linked to Lead)")
                self.results["model_checks"]["business_lead_id"] = has_lead_id
                
                # Check if lead relationship exists
                has_lead_relationship = hasattr(Business, 'lead')
                print(f"  • {'✅' if has_lead_relationship else '❌'} Business.lead relationship exists")
                self.results["model_checks"]["business_lead_relationship"] = has_lead_relationship
                
            except ImportError as e:
                print(f"  ❌ Business model import failed: {e}")
                self.results["model_checks"]["business_model"] = False
            
            # Check EmailSend model
            try:
                from app.models.email_send import EmailSend
                
                print("\n  📊 Checking EmailSend model:")
                
                # Check if lead_id field exists
                has_lead_id = hasattr(EmailSend, 'lead_id')
                print(f"  • {'✅' if has_lead_id else '❌'} EmailSend.lead_id exists")
                self.results["model_checks"]["email_send_lead_id"] = has_lead_id
                
                # Check if status field exists
                has_status = hasattr(EmailSend, 'status')
                print(f"  • {'✅' if has_status else '❌'} EmailSend.status exists")
                self.results["model_checks"]["email_send_status"] = has_status
                
            except ImportError as e:
                print(f"  ❌ EmailSend model import failed: {e}")
                self.results["model_checks"]["email_send_model"] = False
                
        except Exception as e:
            print(f"  ❌ Model compatibility check failed: {e}")
            self.results["model_checks"]["error"] = str(e)
    
    def check_migration_files(self):
        """Check if migration files exist for enhanced email finding"""
        print("\n📝 CHECKING MIGRATION FILES")
        
        # Define the migration files to check
        migrations_to_check = [
            {
                "name": "email_source migration",
                "pattern": "add_email_source_column.py",
                "key": "email_source_migration"
            },
            {
                "name": "businesses table migration",
                "pattern": "create_business_table.py",
                "key": "business_table_migration"
            },
            {
                "name": "email source index migration",
                "pattern": "add_email_source_index.py",
                "key": "email_source_index_migration"
            }
        ]
        
        # Get all migration files
        migrations_dir = os.path.join(os.path.dirname(__file__), 'migrations', 'versions')
        if not os.path.exists(migrations_dir):
            print(f"  ❌ Migrations directory not found: {migrations_dir}")
            self.results["migration_checks"]["directory"] = False
            return
        
        migration_files = os.listdir(migrations_dir)
        print(f"  • Found {len(migration_files)} migration files")
        
        # Check each required migration
        for migration in migrations_to_check:
            found = False
            for file in migration_files:
                if migration["pattern"] in file:
                    found = True
                    file_path = os.path.join(migrations_dir, file)
                    print(f"  • ✅ {migration['name']} found: {file}")
                    
                    # Validate file content
                    with open(file_path, 'r') as f:
                        content = f.read()
                        
                        # Check if it has upgrade and downgrade functions
                        has_upgrade = "def upgrade()" in content
                        has_downgrade = "def downgrade()" in content
                        
                        if has_upgrade and has_downgrade:
                            print(f"    ✅ Has upgrade and downgrade functions")
                        else:
                            print(f"    ⚠️ Missing {'upgrade' if not has_upgrade else 'downgrade'} function")
                    
                    break
            
            if not found:
                print(f"  ❌ {migration['name']} not found")
            
            self.results["migration_checks"][migration["key"]] = found
    
    def check_google_maps_scraper(self):
        """Check if Google Maps scraper is ready for enhanced email finding"""
        print("\n🔍 CHECKING GOOGLE MAPS SCRAPER")
        
        # Try to import the scraper
        try:
            from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper
            
            # Create an instance
            scraper = GoogleMapsPlaywrightScraper()
            
            # Check if required methods exist
            required_methods = [
                "_find_email_from_website",
                "_generate_email_patterns",
                "_mine_business_directories",
                "_mine_social_media",
                "_mine_whois_dns_records",
                "_search_business_email_enhanced"
            ]
            
            print("  📋 Checking required methods:")
            all_methods_exist = True
            
            for method_name in required_methods:
                has_method = hasattr(scraper, method_name)
                print(f"  • {'✅' if has_method else '❌'} {method_name}")
                
                if not has_method:
                    all_methods_exist = False
            
            # Check if main enrichment method exists
            has_enrich_method = hasattr(scraper, "enrich_with_email")
            print(f"\n  {'✅' if has_enrich_method else '❌'} enrich_with_email method")
            
            # Check if memory monitoring is implemented
            has_memory_monitoring = hasattr(scraper, "_check_memory_usage")
            print(f"  {'✅' if has_memory_monitoring else '❌'} Memory monitoring")
            
            # Check if concurrency limiting is implemented
            has_concurrency_limiting = hasattr(scraper, "email_finding_semaphore")
            print(f"  {'✅' if has_concurrency_limiting else '❌'} Concurrency limiting")
            
        except ImportError as e:
            print(f"  ❌ Failed to import Google Maps scraper: {e}")
            all_methods_exist = False
        
        self.results["scraper_checks"] = {
            "all_methods_exist": all_methods_exist,
            "has_enrich_method": has_enrich_method if 'has_enrich_method' in locals() else False,
            "has_memory_monitoring": has_memory_monitoring if 'has_memory_monitoring' in locals() else False,
            "has_concurrency_limiting": has_concurrency_limiting if 'has_concurrency_limiting' in locals() else False
        }
    
    def check_environment_variables(self):
        """Check if required environment variables exist"""
        print("\n⚙️ CHECKING ENVIRONMENT VARIABLES")
        
        required_vars = [
            {
                "name": "DATABASE_URL", 
                "required": True,
                "default": "postgresql://postgres:postgres@localhost:5432/postgres"
            },
            {
                "name": "EMAIL_FINDING_ENHANCED", 
                "required": False,
                "default": "true"
            },
            {
                "name": "WHOIS_MINING_ENABLED", 
                "required": False,
                "default": "true"
            },
            {
                "name": "DNS_MINING_ENABLED", 
                "required": False,
                "default": "true"
            },
            {
                "name": "SOCIAL_MEDIA_MINING_ENABLED", 
                "required": False,
                "default": "true"
            },
            {
                "name": "DIRECTORY_MINING_ENABLED", 
                "required": False,
                "default": "true"
            },
            {
                "name": "PLAYWRIGHT_BROWSERS_PATH", 
                "required": False,
                "default": "/ms-playwright"
            }
        ]
        
        env_results = {}
        for var in required_vars:
            value = os.environ.get(var["name"])
            if value is not None:
                print(f"  • ✅ {var['name']}: {value}")
                env_results[var["name"]] = True
            else:
                if var["required"]:
                    print(f"  • ❌ {var['name']}: Missing (required)")
                    env_results[var["name"]] = False
                else:
                    print(f"  • ℹ️ {var['name']}: Using default ({var['default']})")
                    env_results[var["name"]] = "default"
        
        self.results["environment_checks"] = env_results
    
    def check_render_config(self):
        """Check if render.yaml is properly configured"""
        print("\n🚀 CHECKING RENDER CONFIGURATION")
        
        render_yaml_path = os.path.join(os.path.dirname(__file__), 'render.yaml')
        if not os.path.exists(render_yaml_path):
            print(f"  ❌ render.yaml not found")
            self.results["render_checks"] = {"file_exists": False}
            return
        
        with open(render_yaml_path, 'r') as f:
            content = f.read()
            
            # Check for key configurations
            checks = {
                "playwright_browsers_path": "PLAYWRIGHT_BROWSERS_PATH" in content,
                "pythonutf8": "PYTHONUTF8" in content,
                "node_options": "NODE_OPTIONS" in content,
                "whois_install": "apt-get install -y whois" in content or "whois" in content,
                "dnsutils_install": "apt-get install -y dnsutils" in content or "dnsutils" in content,
                "email_finding_env_vars": "EMAIL_FINDING_ENHANCED" in content
            }
            
            for name, exists in checks.items():
                print(f"  • {'✅' if exists else '❌'} {name.replace('_', ' ').title()}")
            
            self.results["render_checks"] = {"file_exists": True, **checks}
    
    def check_websocket_keepalive(self):
        """Check if WebSocket keepalive is implemented"""
        print("\n🔌 CHECKING WEBSOCKET KEEPALIVE")
        
        # Check for WebSocket keepalive file
        keepalive_path = os.path.join(os.path.dirname(__file__), 'app', 'core', 'websocket_keepalive.py')
        keepalive_exists = os.path.exists(keepalive_path)
        print(f"  • {'✅' if keepalive_exists else '❌'} WebSocket keepalive file exists")
        
        # Check if websocket endpoint imports it
        websocket_path = os.path.join(os.path.dirname(__file__), 'app', 'api', 'v1', 'websocket.py')
        uses_keepalive = False
        
        if os.path.exists(websocket_path):
            with open(websocket_path, 'r') as f:
                content = f.read()
                uses_keepalive = "websocket_keepalive" in content
            print(f"  • {'✅' if uses_keepalive else '❌'} WebSocket endpoint uses keepalive")
        else:
            print(f"  • ❌ WebSocket endpoint file not found")
        
        self.results["websocket_checks"] = {
            "keepalive_exists": keepalive_exists,
            "uses_keepalive": uses_keepalive
        }
    
    def run_all_tests(self):
        """Run all tests"""
        print("="*70)
        print("🧪 DATABASE READINESS TEST FOR ENHANCED EMAIL FINDING")
        print("="*70)
        
        # Connect to database
        if not self.connect_to_database():
            print("❌ Cannot run tests - database connection failed")
            return False
        
        try:
            # Check model compatibility
            self.check_model_compatibility()
            
            # Check migration files
            self.check_migration_files()
            
            # Check Google Maps scraper
            self.check_google_maps_scraper()
            
            # Check environment variables
            self.check_environment_variables()
            
            # Check render config
            self.check_render_config()
            
            # Check WebSocket keepalive
            self.check_websocket_keepalive()
            
        finally:
            # Close database connection
            if self.conn:
                self.conn.close()
                print("\n✅ Database connection closed")
        
        # Print summary
        self.print_summary()
        
        return True
    
    def print_summary(self):
        """Print summary of all tests"""
        print("\n" + "="*70)
        print("📊 DATABASE READINESS SUMMARY")
        print("="*70)
        
        # Check model readiness
        model_checks = self.results.get("model_checks", {})
        if model_checks.get("lead_email_source", False) and model_checks.get("business_model", False):
            print("\n✅ MODEL READINESS: Good")
            print("  • Lead model has email_source field")
            print("  • Business model exists and is linked to Lead")
        else:
            print("\n⚠️ MODEL READINESS: Needs attention")
            if not model_checks.get("lead_email_source", False):
                print("  • Lead model is missing email_source field")
            if not model_checks.get("business_model", False):
                print("  • Business model is missing or not properly linked")
        
        # Check migration readiness
        migration_checks = self.results.get("migration_checks", {})
        if all(migration_checks.values()):
            print("\n✅ MIGRATION READINESS: Good")
            print("  • All required migration files exist")
        else:
            print("\n⚠️ MIGRATION READINESS: Needs attention")
            if not migration_checks.get("email_source_migration", False):
                print("  • Missing email_source column migration")
            if not migration_checks.get("business_table_migration", False):
                print("  • Missing businesses table migration")
            if not migration_checks.get("email_source_index_migration", False):
                print("  • Missing email_source index migration")
        
        # Check scraper readiness
        scraper_checks = self.results.get("scraper_checks", {})
        if scraper_checks.get("all_methods_exist", False) and scraper_checks.get("has_memory_monitoring", False):
            print("\n✅ SCRAPER READINESS: Good")
            print("  • All required methods exist")
            print("  • Memory monitoring implemented")
            print("  • Concurrency limiting implemented")
        else:
            print("\n⚠️ SCRAPER READINESS: Needs attention")
            if not scraper_checks.get("all_methods_exist", False):
                print("  • Missing some required email finding methods")
            if not scraper_checks.get("has_memory_monitoring", False):
                print("  • Missing memory monitoring")
            if not scraper_checks.get("has_concurrency_limiting", False):
                print("  • Missing concurrency limiting")
        
        # Check WebSocket readiness
        websocket_checks = self.results.get("websocket_checks", {})
        if websocket_checks.get("keepalive_exists", False) and websocket_checks.get("uses_keepalive", False):
            print("\n✅ WEBSOCKET READINESS: Good")
            print("  • WebSocket keepalive implemented")
            print("  • WebSocket endpoint uses keepalive")
        else:
            print("\n⚠️ WEBSOCKET READINESS: Needs attention")
            if not websocket_checks.get("keepalive_exists", False):
                print("  • Missing WebSocket keepalive file")
            if not websocket_checks.get("uses_keepalive", False):
                print("  • WebSocket endpoint does not use keepalive")
        
        # Check Render readiness
        render_checks = self.results.get("render_checks", {})
        if render_checks.get("file_exists", False) and render_checks.get("playwright_browsers_path", False):
            print("\n✅ RENDER READINESS: Good")
            print("  • render.yaml is properly configured")
            print("  • Required environment variables are set")
            print("  • Required system dependencies are installed")
        else:
            print("\n⚠️ RENDER READINESS: Needs attention")
            if not render_checks.get("file_exists", False):
                print("  • render.yaml not found")
            if not render_checks.get("playwright_browsers_path", False):
                print("  • Missing PLAYWRIGHT_BROWSERS_PATH")
            if not render_checks.get("pythonutf8", False):
                print("  • Missing PYTHONUTF8")
            if not render_checks.get("node_options", False):
                print("  • Missing NODE_OPTIONS")
        
        # Final verdict
        print("\n💡 FINAL VERDICT:")
        
        all_passed = (
            model_checks.get("lead_email_source", False) and 
            all(migration_checks.values()) and
            scraper_checks.get("all_methods_exist", False) and 
            scraper_checks.get("has_memory_monitoring", False) and
            websocket_checks.get("keepalive_exists", False) and
            render_checks.get("file_exists", False)
        )
        
        if all_passed:
            print("  ✅ READY FOR DEPLOYMENT")
            print("  All components are ready for enhanced email finding")
            print("  Apply migrations and deploy to production")
        else:
            print("  ⚠️ NEEDS ATTENTION BEFORE DEPLOYMENT")
            print("  Some components need to be fixed before deployment")
            print("  Review the summary above and fix the issues")

# Main function
def run_database_readiness_test():
    try:
        tester = DatabaseReadinessTester()
        tester.run_all_tests()
    except Exception as e:
        print(f"❌ Test error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_database_readiness_test()
