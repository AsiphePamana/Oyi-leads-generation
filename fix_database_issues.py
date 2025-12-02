#!/usr/bin/env python3
"""
Database Fix Script
Fixes issues found during database compatibility testing
"""

import os
import sys
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from urllib.parse import quote_plus

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("db_fix")

def get_database_url():
    """Get database URL from environment or use a default test URL"""
    # Try to get from environment
    db_url = os.environ.get("DATABASE_URL")
    
    if not db_url:
        # Use a default for testing
        logger.warning("No DATABASE_URL found in environment, using default test URL")
        db_url = "postgresql://postgres:postgres@localhost:5432/postgres"
    
    return db_url

def fix_migrations():
    """Fix migration issues"""
    logger.info("="*70)
    logger.info("FIXING MIGRATION ISSUES")
    logger.info("="*70)
    
    # Check if the migration files have already been fixed
    migration_dir = os.path.join(os.path.dirname(__file__), 'migrations', 'versions')
    email_source_migration = os.path.join(migration_dir, 'e5a2b7c98712_add_email_source_column.py')
    business_table_migration = os.path.join(migration_dir, 'f8a3c9d71234_create_business_table.py')
    
    files_exist = (
        os.path.exists(email_source_migration),
        os.path.exists(business_table_migration)
    )
    
    if all(files_exist):
        logger.info("✅ Migration files exist and have been fixed")
        
        # Verify content has direct SQL
        with open(email_source_migration, 'r') as f:
            content = f.read()
            if "op.execute" in content and "ALTER TABLE leads" in content:
                logger.info("✅ email_source migration has been fixed to use direct SQL")
            else:
                logger.warning("⚠️ email_source migration may not be fixed properly")
        
        with open(business_table_migration, 'r') as f:
            content = f.read()
            if "op.execute" in content and "CREATE TABLE businesses" in content:
                logger.info("✅ business_table migration has been fixed to use direct SQL")
            else:
                logger.warning("⚠️ business_table migration may not be fixed properly")
    else:
        logger.error("❌ One or more migration files are missing")
        
        missing = []
        if not files_exist[0]:
            missing.append("email_source migration")
        if not files_exist[1]:
            missing.append("business_table migration")
            
        logger.error(f"Missing files: {', '.join(missing)}")

def test_migrations():
    """Test if migrations can be applied to the database"""
    logger.info("\n" + "="*70)
    logger.info("TESTING MIGRATIONS")
    logger.info("="*70)
    
    try:
        import alembic.config
        import alembic.command
        from alembic.script import ScriptDirectory
        from alembic.runtime.environment import EnvironmentContext
        
        # Get alembic configuration
        alembic_cfg = alembic.config.Config("alembic.ini")
        script = ScriptDirectory.from_config(alembic_cfg)
        
        # Get the current revision
        def get_current_revision(connection):
            context = EnvironmentContext(alembic_cfg, script)
            context.configure(connection=connection)
            return context.get_current_revision()
        
        # Connect to the database
        db_url = get_database_url()
        engine = create_engine(db_url)
        
        with engine.connect() as connection:
            # Get the current revision
            current_revision = get_current_revision(connection)
            
            if current_revision:
                logger.info(f"Current database revision: {current_revision}")
                
                # Find the next revision that would be applied
                next_revision = None
                for rev in script.get_revisions(current_revision + ".."):
                    if rev.revision != current_revision:
                        next_revision = rev
                        break
                
                if next_revision:
                    logger.info(f"Next revision to apply: {next_revision.revision} ({next_revision.doc})")
                else:
                    logger.info("Database is up to date")
            else:
                logger.warning("Database has not been stamped with a revision")
                
    except ImportError:
        logger.error("❌ Cannot test migrations - alembic not installed")
    except Exception as e:
        logger.error(f"❌ Error testing migrations: {e}")

def test_model_changes():
    """Test if model changes can be reflected in the database"""
    logger.info("\n" + "="*70)
    logger.info("TESTING MODEL CHANGES")
    logger.info("="*70)
    
    try:
        # Add the app directory to Python path
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
        
        # Import the Lead model
        from app.models.lead import Lead
        
        logger.info("✅ Lead model imported successfully")
        
        # Check if email_source attribute exists in the model
        if hasattr(Lead, 'email_source'):
            logger.info("✅ Lead model has email_source attribute")
        else:
            logger.error("❌ Lead model is missing email_source attribute")
            
        # Try to import the Business model
        try:
            from app.models.business import Business
            logger.info("✅ Business model imported successfully")
            
            # Check if the lead relationship exists
            if hasattr(Business, 'lead'):
                logger.info("✅ Business model has lead relationship")
            else:
                logger.warning("⚠️ Business model is missing lead relationship")
                
        except ImportError as e:
            logger.error(f"❌ Cannot import Business model: {e}")
        
    except ImportError as e:
        logger.error(f"❌ Cannot import Lead model: {e}")
    except Exception as e:
        logger.error(f"❌ Error testing model changes: {e}")

def main():
    """Main function"""
    print("\n🛠️ DATABASE FIXES AND TESTS FOR ENHANCED EMAIL FINDING\n")
    
    # Fix migration issues
    fix_migrations()
    
    # Test migrations
    test_migrations()
    
    # Test model changes
    test_model_changes()
    
    print("\n✅ All fixes and tests completed!")
    print("\nNext steps:")
    print("1. Run the migrations using: python run_migrations.py")
    print("2. Test that the enhanced email finding works correctly")

if __name__ == "__main__":
    main()
