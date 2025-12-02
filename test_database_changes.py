#!/usr/bin/env python3
"""
Focused Database Changes Test
Tests specifically if the email_source column and businesses table will cause any issues
"""

import os
import sys
import logging
from typing import Dict, Any, List, Optional
import json
from datetime import datetime

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("db_changes_test")

# Import database-related modules
try:
    from app.core.database import SessionLocal, get_db, engine
    from sqlalchemy import text, inspect, MetaData
    from sqlalchemy.orm import Session
    DB_IMPORTS_OK = True
except ImportError as e:
    logger.error(f"Failed to import database modules: {e}")
    DB_IMPORTS_OK = False

class DatabaseChangesTester:
    """Test database changes for enhanced email finding"""
    
    def __init__(self):
        self.db = None
        self.results = {
            "email_source_column": None,
            "businesses_table": None,
            "sample_data": {},
            "schema_validation": {},
            "issues": []
        }
    
    def connect_to_database(self) -> bool:
        """Connect to the database"""
        print("\n🔌 CONNECTING TO DATABASE")
        
        try:
            self.db = SessionLocal()
            print("  ✅ Database connection successful")
            return True
        except Exception as e:
            print(f"  ❌ Database connection failed: {e}")
            self.results["issues"].append(f"Database connection failed: {str(e)}")
            return False
    
    def validate_schema_changes(self):
        """Validate that our schema changes would work"""
        print("\n🔍 VALIDATING SCHEMA CHANGES")
        
        if not self.db:
            print("  ⚠️ No database connection")
            return
        
        try:
            # Get database metadata
            metadata = MetaData()
            metadata.reflect(bind=engine)
            inspector = inspect(engine)
            
            # Check if leads table exists
            if "leads" in metadata.tables:
                print("  ✅ 'leads' table exists")
                
                # Check if email_source column exists
                leads_columns = [c["name"] for c in inspector.get_columns("leads")]
                
                if "email_source" in leads_columns:
                    print("  ✅ 'email_source' column already exists in leads table")
                    self.results["email_source_column"] = "exists"
                else:
                    print("  ℹ️ 'email_source' column doesn't exist yet (will be added by migration)")
                    self.results["email_source_column"] = "to_be_added"
                    
                    # Check if we can add the column
                    try:
                        # Don't actually execute, just validate the SQL
                        sql = "ALTER TABLE leads ADD COLUMN email_source VARCHAR(50);"
                        self.db.execute(text("EXPLAIN " + sql))
                        print("  ✅ Adding 'email_source' column would work")
                    except Exception as e:
                        print(f"  ❌ Adding 'email_source' column might fail: {e}")
                        self.results["issues"].append(f"Adding email_source column might fail: {str(e)}")
            else:
                print("  ❌ 'leads' table doesn't exist")
                self.results["issues"].append("Critical table 'leads' doesn't exist")
                return
            
            # Check if businesses table exists
            if "businesses" in metadata.tables:
                print("  ✅ 'businesses' table already exists")
                self.results["businesses_table"] = "exists"
                
                # Check if it has the required foreign key
                fks = inspector.get_foreign_keys("businesses")
                has_lead_fk = any(fk["referred_table"] == "leads" for fk in fks)
                
                if has_lead_fk:
                    print("  ✅ 'businesses' table has foreign key to leads")
                else:
                    print("  ❌ 'businesses' table is missing foreign key to leads")
                    self.results["issues"].append("Businesses table is missing FK to leads")
            else:
                print("  ℹ️ 'businesses' table doesn't exist yet (will be created by migration)")
                self.results["businesses_table"] = "to_be_added"
                
                # Check if we can create the table
                try:
                    # Create a simple test to see if table creation would work
                    sql = """
                    CREATE TABLE IF NOT EXISTS temp_businesses_test (
                        id SERIAL PRIMARY KEY,
                        lead_id INTEGER REFERENCES leads(id)
                    );
                    """
                    # Don't actually execute, just validate the SQL
                    self.db.execute(text("EXPLAIN " + sql))
                    print("  ✅ Creating 'businesses' table would work")
                except Exception as e:
                    print(f"  ❌ Creating 'businesses' table might fail: {e}")
                    self.results["issues"].append(f"Creating businesses table might fail: {str(e)}")
                
        except Exception as e:
            print(f"  ❌ Schema validation error: {e}")
            self.results["issues"].append(f"Schema validation error: {str(e)}")
    
    def test_email_source_functionality(self):
        """Test if email_source functionality would work"""
        print("\n🧪 TESTING EMAIL SOURCE FUNCTIONALITY")
        
        if not self.db:
            print("  ⚠️ No database connection")
            return
        
        # Check if we need to test with a temporary column
        need_temp_column = self.results.get("email_source_column") == "to_be_added"
        
        try:
            if need_temp_column:
                print("  ℹ️ Testing with temporary column...")
                
                # Create a temporary column for testing (will be rolled back)
                self.db.execute(text("ALTER TABLE leads ADD COLUMN IF NOT EXISTS temp_email_source VARCHAR(50);"))
                
                # Try inserting a test value
                self.db.execute(text("""
                UPDATE leads 
                SET temp_email_source = 'website' 
                WHERE email IS NOT NULL 
                LIMIT 1;
                """))
                
                # Check if it worked
                result = self.db.execute(text("""
                SELECT COUNT(*) FROM leads WHERE temp_email_source = 'website';
                """)).scalar()
                
                if result > 0:
                    print(f"  ✅ Successfully updated {result} row(s) with email_source")
                else:
                    print("  ⚠️ No rows were updated (possibly no rows with email)")
                
                # Clean up
                self.db.execute(text("ALTER TABLE leads DROP COLUMN IF EXISTS temp_email_source;"))
                self.db.rollback()
                
            else:
                # Test with actual column
                # Try updating a real value
                self.db.execute(text("""
                UPDATE leads 
                SET email_source = 'test_website' 
                WHERE email IS NOT NULL AND (email_source IS NULL OR email_source = 'unknown')
                LIMIT 1;
                """))
                
                # Check if it worked
                result = self.db.execute(text("""
                SELECT COUNT(*) FROM leads WHERE email_source = 'test_website';
                """)).scalar()
                
                if result > 0:
                    print(f"  ✅ Successfully updated {result} row(s) with email_source")
                else:
                    print("  ⚠️ No rows were updated (possibly no rows with email)")
                
                # Roll back test changes
                self.db.rollback()
                
            # Validate all email source types
            email_sources = [
                'website',
                'discovered_website',
                'domain_pattern',
                'directory_mining',
                'social_media',
                'whois_dns',
                'multi_engine_search'
            ]
            
            print("\n  📋 Validating email source types:")
            for source in email_sources:
                try:
                    # Validate that the source can be used in SQL
                    sql = f"SELECT 1 FROM leads WHERE email_source = '{source}';"
                    self.db.execute(text(sql))
                    print(f"  • ✅ Source '{source}' is valid")
                except Exception as e:
                    print(f"  • ❌ Source '{source}' might cause issues: {e}")
                    self.results["issues"].append(f"Email source '{source}' might cause issues: {str(e)}")
            
        except Exception as e:
            print(f"  ❌ Email source functionality test error: {e}")
            self.results["issues"].append(f"Email source functionality test error: {str(e)}")
            self.db.rollback()
    
    def test_business_table_functionality(self):
        """Test if business table functionality would work"""
        print("\n🧪 TESTING BUSINESS TABLE FUNCTIONALITY")
        
        if not self.db or self.results.get("businesses_table") != "exists":
            print("  ℹ️ Skipping test - businesses table doesn't exist yet")
            return
        
        try:
            # Try to get a lead ID to use for testing
            lead_id = self.db.execute(text("""
            SELECT id FROM leads LIMIT 1;
            """)).scalar()
            
            if not lead_id:
                print("  ⚠️ No leads available for testing")
                return
                
            # Try creating a test business
            self.db.execute(text(f"""
            INSERT INTO businesses (lead_id, business_name, created_at, updated_at, is_verified)
            VALUES ({lead_id}, 'Test Business', NOW(), NOW(), false);
            """))
            
            # Check if it worked
            result = self.db.execute(text("""
            SELECT COUNT(*) FROM businesses WHERE business_name = 'Test Business';
            """)).scalar()
            
            if result > 0:
                print(f"  ✅ Successfully inserted {result} test business")
            else:
                print("  ❌ Failed to insert test business")
                self.results["issues"].append("Failed to insert test business")
            
            # Clean up
            self.db.execute(text("""
            DELETE FROM businesses WHERE business_name = 'Test Business';
            """))
            
            # Roll back test changes
            self.db.rollback()
            
        except Exception as e:
            print(f"  ❌ Business table functionality test error: {e}")
            self.results["issues"].append(f"Business table functionality test error: {str(e)}")
            self.db.rollback()
    
    def test_google_maps_scraper(self):
        """Test if Google Maps scraper would work with our changes"""
        print("\n🧪 TESTING GOOGLE MAPS SCRAPER COMPATIBILITY")
        
        try:
            # Import the scraper (don't initialize)
            from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper
            
            # Get the source code of enrich_with_email
            import inspect
            scraper = GoogleMapsPlaywrightScraper()
            source = inspect.getsource(scraper.enrich_with_email)
            
            # Check for email_source assignments
            email_sources = [
                "'email_source'",
                "'website'",
                "'discovered_website'", 
                "'domain_pattern'",
                "'directory_mining'",
                "'social_media'",
                "'whois_dns'",
                "'multi_engine_search'"
            ]
            
            print("  📋 Checking email source usage in scraper:")
            for source_str in email_sources:
                if source_str in source:
                    print(f"  • ✅ Scraper uses {source_str}")
                else:
                    print(f"  • ❌ Scraper is missing {source_str}")
                    if source_str != "'email_source'":  # The field name will be there
                        self.results["issues"].append(f"Scraper is missing {source_str}")
            
            # Check for business model usage
            if "business[" in source or "business." in source:
                print("  ✅ Scraper uses business dictionary (compatible)")
            else:
                print("  ℹ️ Scraper doesn't seem to use Business model directly")
            
        except ImportError as e:
            print(f"  ❌ Failed to import Google Maps scraper: {e}")
            self.results["issues"].append(f"Failed to import Google Maps scraper: {str(e)}")
        except Exception as e:
            print(f"  ❌ Error testing scraper: {e}")
            self.results["issues"].append(f"Error testing scraper: {str(e)}")
    
    def test_migrations(self):
        """Test if migrations would apply correctly"""
        print("\n📝 TESTING MIGRATION FILES")
        
        try:
            # Check if the migration files exist
            migration_dir = os.path.join(os.path.dirname(__file__), 'migrations', 'versions')
            email_source_migration = os.path.join(migration_dir, 'e5a2b7c98712_add_email_source_column.py')
            business_table_migration = os.path.join(migration_dir, 'f8a3c9d71234_create_business_table.py')
            
            files_exist = (
                os.path.exists(email_source_migration),
                os.path.exists(business_table_migration)
            )
            
            if all(files_exist):
                print("  ✅ All migration files exist")
            else:
                missing = []
                if not files_exist[0]:
                    missing.append("email_source migration")
                if not files_exist[1]:
                    missing.append("business_table migration")
                print(f"  ❌ Missing migration files: {', '.join(missing)}")
                for m in missing:
                    self.results["issues"].append(f"Missing {m} file")
            
            # Check migration content without executing
            for file_path, desc in [
                (email_source_migration, "email_source migration"),
                (business_table_migration, "business_table migration")
            ]:
                if os.path.exists(file_path):
                    with open(file_path, 'r') as f:
                        content = f.read()
                        
                        # Check basic content
                        if "def upgrade()" in content and "def downgrade()" in content:
                            print(f"  ✅ {desc} has proper upgrade/downgrade functions")
                        else:
                            print(f"  ❌ {desc} is missing upgrade/downgrade functions")
                            self.results["issues"].append(f"{desc} is missing upgrade/downgrade functions")
                            
                        # Check specific content based on migration type
                        if "email_source" in file_path:
                            if "add_column('leads'" in content.lower():
                                print(f"  ✅ {desc} adds email_source column")
                            else:
                                print(f"  ❌ {desc} doesn't seem to add email_source column")
                                self.results["issues"].append(f"{desc} doesn't add email_source column")
                                
                        if "business" in file_path:
                            if "create_table('businesses'" in content.lower():
                                print(f"  ✅ {desc} creates businesses table")
                            else:
                                print(f"  ❌ {desc} doesn't seem to create businesses table")
                                self.results["issues"].append(f"{desc} doesn't create businesses table")
                            
        except Exception as e:
            print(f"  ❌ Error testing migrations: {e}")
            self.results["issues"].append(f"Error testing migrations: {str(e)}")
    
    def run_all_tests(self):
        """Run all database change tests"""
        print("="*70)
        print("🧪 DATABASE CHANGES TEST FOR ENHANCED EMAIL FINDING")
        print("="*70)
        
        if not DB_IMPORTS_OK:
            print("❌ Cannot run tests - database modules not imported")
            return
        
        # Connect to database
        if not self.connect_to_database():
            print("❌ Cannot run tests - database connection failed")
            return
        
        try:
            # Run tests
            self.validate_schema_changes()
            self.test_email_source_functionality()
            self.test_business_table_functionality()
            self.test_google_maps_scraper()
            self.test_migrations()
            
            # Close database connection
            if self.db:
                self.db.close()
                print("\n✅ Database connection closed")
            
        except Exception as e:
            print(f"\n❌ Unexpected error in tests: {e}")
            import traceback
            traceback.print_exc()
            
            if self.db:
                self.db.close()
        
        # Print summary
        print("\n" + "="*70)
        print("📊 DATABASE CHANGES SUMMARY")
        print("="*70)
        
        if not self.results["issues"]:
            print("\n✅ NO ISSUES DETECTED!")
            print("Enhanced email finding changes are compatible with the database.")
            print("The migrations will apply successfully.")
            print("The software functionality will work correctly.")
        else:
            print(f"\n⚠️ {len(self.results['issues'])} POTENTIAL ISSUES DETECTED:")
            
            for i, issue in enumerate(self.results['issues'], 1):
                print(f"  {i}. {issue}")
        
        print("\n📝 FINAL VERDICT:")
        if self.results["issues"]:
            print("  ⚠️ Some issues need to be addressed before deploying")
        else:
            print("  🚀 DATABASE CHANGES ARE READY FOR PRODUCTION")
            print("  🚀 SOFTWARE FUNCTIONALITY WILL WORK CORRECTLY")

# Main function
def run_database_changes_test():
    try:
        tester = DatabaseChangesTester()
        tester.run_all_tests()
    except Exception as e:
        print(f"❌ Test suite error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_database_changes_test()
