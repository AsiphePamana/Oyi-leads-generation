#!/usr/bin/env python3
"""
Database Migration Script for Enhanced Email Finding
This script runs the migrations to update the database schema
"""

import os
import sys
import subprocess
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("migration_script")

def run_command(command):
    """Run a shell command and log output"""
    logger.info(f"Running: {' '.join(command)}")
    
    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True
    )
    
    if result.returncode == 0:
        logger.info("Command succeeded")
        if result.stdout:
            for line in result.stdout.splitlines():
                logger.info(f"  {line}")
        return True
    else:
        logger.error("Command failed")
        if result.stderr:
            for line in result.stderr.splitlines():
                logger.error(f"  {line}")
        return False

def run_migrations():
    """Run database migrations using alembic"""
    logger.info("="*70)
    logger.info("DATABASE MIGRATION FOR ENHANCED EMAIL FINDING")
    logger.info("="*70)
    
    # Check if alembic is installed
    try:
        import alembic
        logger.info(f"Using alembic version {alembic.__version__}")
    except ImportError:
        logger.error("Alembic not installed. Please run: pip install alembic")
        return False
    
    # Check if alembic.ini exists
    if not os.path.exists("alembic.ini"):
        logger.error("alembic.ini not found. Make sure you're in the correct directory.")
        return False
    
    # Run migrations
    logger.info("Running database migrations...")
    
    # Check current revision
    if not run_command(["alembic", "current"]):
        logger.error("Failed to check current revision")
        return False
    
    # Run upgrade to head
    if not run_command(["alembic", "upgrade", "head"]):
        logger.error("Migration failed")
        return False
    
    # Verify migrations
    logger.info("Verifying migrations...")
    if not run_command(["alembic", "current"]):
        logger.error("Failed to verify migration")
        return False
    
    logger.info("="*70)
    logger.info("MIGRATION SUCCESSFUL!")
    logger.info("="*70)
    logger.info("The database schema has been updated to support enhanced email finding")
    logger.info("Summary of changes:")
    logger.info("  • Added 'email_source' column to 'leads' table")
    logger.info("  • Created 'businesses' table linked to leads")
    
    return True

def create_backup():
    """Create a database backup before migrating"""
    try:
        # Get database URL from environment
        db_url = os.environ.get("DATABASE_URL")
        if not db_url:
            logger.warning("DATABASE_URL not found in environment variables")
            return False
        
        # Parse database URL to get credentials and database name
        # Format: postgresql://username:password@hostname:port/database
        parts = db_url.split("://")[1].split("@")
        credentials = parts[0].split(":")
        username = credentials[0]
        hostname_db = parts[1].split("/")
        database = hostname_db[1].split("?")[0]
        
        # Create backup filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"db_backup_{timestamp}.sql"
        
        # Run pg_dump to create backup
        logger.info(f"Creating database backup: {backup_file}")
        
        command = [
            "pg_dump",
            "-U", username,
            "-h", hostname_db[0].split(":")[0],
            "-d", database,
            "-f", backup_file
        ]
        
        # For safety, don't log the command with username
        logger.info("Running pg_dump to create backup")
        
        # Run the backup command
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            env={"PGPASSWORD": credentials[1]}
        )
        
        if result.returncode == 0:
            logger.info(f"Backup created: {backup_file}")
            return True
        else:
            logger.error("Backup failed")
            if result.stderr:
                for line in result.stderr.splitlines():
                    logger.error(f"  {line}")
            return False
    
    except Exception as e:
        logger.error(f"Failed to create backup: {e}")
        return False

def main():
    """Main function"""
    # Prompt to create backup
    backup_response = input("Create database backup before migrating? (y/n): ")
    
    if backup_response.lower() == 'y':
        if create_backup():
            logger.info("Backup created successfully")
        else:
            logger.warning("Backup failed. Do you want to continue without a backup? (y/n): ")
            continue_response = input()
            if continue_response.lower() != 'y':
                logger.info("Migration cancelled")
                return
    
    # Prompt to run migrations
    migration_response = input("Run database migrations? (y/n): ")
    
    if migration_response.lower() == 'y':
        if run_migrations():
            logger.info("Enhanced Email Finding is now ready to use!")
            logger.info("You can now start using the following email sources:")
            logger.info("  • website")
            logger.info("  • discovered_website")
            logger.info("  • domain_pattern")
            logger.info("  • directory_mining")
            logger.info("  • social_media")
            logger.info("  • whois_dns")
            logger.info("  • multi_engine_search")
        else:
            logger.error("Migration failed. Please check the logs for details.")
    else:
        logger.info("Migration cancelled")

if __name__ == "__main__":
    main()
