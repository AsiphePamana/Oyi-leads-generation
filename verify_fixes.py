#!/usr/bin/env python3
"""
VERIFY FIXES
Verify that all required fixes have been implemented
"""

import os
import sys
import logging
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("verify_fixes")

def check_file_exists(path, description):
    """Check if a file exists"""
    exists = os.path.exists(path)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {os.path.basename(path)}")
    return exists

def check_content_in_file(path, pattern, description):
    """Check if a pattern exists in a file"""
    if not os.path.exists(path):
        print(f"❌ {description}: {os.path.basename(path)} (file not found)")
        return False
    
    with open(path, "r") as file:
        content = file.read()
        found = pattern in content
        status = "✅" if found else "❌"
        print(f"{status} {description}: {pattern}")
        return found

def verify_model_fixes():
    """Verify model fixes"""
    print("\n" + "="*70)
    print("VERIFYING MODEL FIXES")
    print("="*70)
    
    # Check Lead model
    lead_model_path = "app/models/lead.py"
    lead_model_exists = check_file_exists(lead_model_path, "Lead model")
    if lead_model_exists:
        check_content_in_file(lead_model_path, "email_source", "Lead model has email_source field")
    
    # Check Business model
    business_model_path = "app/models/business.py"
    business_model_exists = check_file_exists(business_model_path, "Business model")
    if business_model_exists:
        check_content_in_file(business_model_path, "lead = relationship", "Business model has Lead relationship")
        check_content_in_file(business_model_path, "lead_id = Column", "Business model has lead_id field")

def verify_migration_fixes():
    """Verify migration fixes"""
    print("\n" + "="*70)
    print("VERIFYING MIGRATION FIXES")
    print("="*70)
    
    # Check migration directory
    migrations_dir = "migrations/versions"
    if not os.path.exists(migrations_dir):
        print(f"❌ Migrations directory not found: {migrations_dir}")
        return
    
    # Check email_source migration
    email_source_found = False
    for filename in os.listdir(migrations_dir):
        if "add_email_source_column.py" in filename:
            email_source_found = True
            print(f"✅ email_source migration: {filename}")
            migration_path = os.path.join(migrations_dir, filename)
            check_content_in_file(migration_path, "ADD COLUMN email_source", "Migration adds email_source column")
    
    if not email_source_found:
        print("❌ email_source migration not found")
    
    # Check businesses table migration
    business_table_found = False
    for filename in os.listdir(migrations_dir):
        if "create_business_table.py" in filename:
            business_table_found = True
            print(f"✅ businesses table migration: {filename}")
            migration_path = os.path.join(migrations_dir, filename)
            check_content_in_file(migration_path, "CREATE TABLE businesses", "Migration creates businesses table")
    
    if not business_table_found:
        print("❌ businesses table migration not found")
    
    # Check email_source index migration
    index_found = False
    for filename in os.listdir(migrations_dir):
        if "add_email_source_index.py" in filename:
            index_found = True
            print(f"✅ email_source index migration: {filename}")
            migration_path = os.path.join(migrations_dir, filename)
            check_content_in_file(migration_path, "CREATE INDEX", "Migration creates index")
    
    if not index_found:
        print("❌ email_source index migration not found")

def verify_websocket_keepalive_fix():
    """Verify WebSocket keepalive fix"""
    print("\n" + "="*70)
    print("VERIFYING WEBSOCKET KEEPALIVE FIX")
    print("="*70)
    
    # Check keepalive file
    keepalive_path = "app/core/websocket_keepalive.py"
    keepalive_exists = check_file_exists(keepalive_path, "WebSocket keepalive file")
    
    if keepalive_exists:
        check_content_in_file(keepalive_path, "start_keepalive", "Keepalive has start method")
        check_content_in_file(keepalive_path, "stop_keepalive", "Keepalive has stop method")
    
    # Check WebSocket endpoint
    websocket_path = "app/api/v1/websocket.py"
    websocket_exists = check_file_exists(websocket_path, "WebSocket endpoint file")
    
    if websocket_exists:
        check_content_in_file(websocket_path, "from app.core.websocket_keepalive", "WebSocket endpoint imports keepalive")

def verify_render_config_fixes():
    """Verify render.yaml fixes"""
    print("\n" + "="*70)
    print("VERIFYING RENDER CONFIG FIXES")
    print("="*70)
    
    # Check render.yaml
    render_path = "render.yaml"
    render_exists = check_file_exists(render_path, "render.yaml")
    
    if render_exists:
        check_content_in_file(render_path, "PLAYWRIGHT_BROWSERS_PATH", "render.yaml has PLAYWRIGHT_BROWSERS_PATH")
        check_content_in_file(render_path, "PYTHONUTF8", "render.yaml has PYTHONUTF8")
        check_content_in_file(render_path, "NODE_OPTIONS", "render.yaml has NODE_OPTIONS")
        check_content_in_file(render_path, "EMAIL_FINDING_ENHANCED", "render.yaml has EMAIL_FINDING_ENHANCED")
        check_content_in_file(render_path, "whois", "render.yaml installs whois")
        check_content_in_file(render_path, "dnsutils", "render.yaml installs dnsutils")

def verify_memory_monitoring_fix():
    """Verify memory monitoring fix"""
    print("\n" + "="*70)
    print("VERIFYING MEMORY MONITORING FIX")
    print("="*70)
    
    # Check Google Maps scraper
    scraper_path = "app/services/scraping/google_maps_playwright.py"
    scraper_exists = check_file_exists(scraper_path, "Google Maps scraper")
    
    if scraper_exists:
        check_content_in_file(scraper_path, "_check_memory_usage", "Scraper has memory monitoring")
        check_content_in_file(scraper_path, "email_finding_semaphore", "Scraper has concurrency limiting")
        check_content_in_file(scraper_path, "gc.collect()", "Scraper has garbage collection")

def main():
    """Main function"""
    print("="*70)
    print("🔍 VERIFYING ALL FIXES")
    print("="*70)
    
    # Verify all fixes
    verify_model_fixes()
    verify_migration_fixes()
    verify_websocket_keepalive_fix()
    verify_render_config_fixes()
    verify_memory_monitoring_fix()
    
    print("\n" + "="*70)
    print("✅ VERIFICATION COMPLETE")
    print("="*70)
    print("\nTo finalize the implementation:")
    print("1. Apply database migrations using: python run_migrations.py")
    print("2. Deploy to Render using render.yaml")
    print("3. Monitor memory usage in production")
    print("4. Adjust concurrency limits if needed")

if __name__ == "__main__":
    main()
