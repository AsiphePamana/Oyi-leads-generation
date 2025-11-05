#!/usr/bin/env python3
"""
COMPREHENSIVE CORS BLOCKING INVESTIGATION
Step-by-step analysis to find the root cause
"""

import sys
from app.core.database import SessionLocal
from sqlalchemy import inspect, text
import traceback

print("=" * 80)
print("  CORS BLOCKING ROOT CAUSE INVESTIGATION")
print("=" * 80)

db = SessionLocal()
inspector = inspect(db.bind)

# STEP 1: Check Database Connection
print("\n[STEP 1] DATABASE CONNECTION")
print("-" * 80)
try:
    db.execute(text("SELECT 1"))
    print("✅ Database connection: WORKING")
except Exception as e:
    print(f"❌ Database connection: FAILED - {e}")
    sys.exit(1)

# STEP 2: Check All Tables
print("\n[STEP 2] DATABASE TABLES")
print("-" * 80)
tables = inspector.get_table_names()
print(f"Total tables: {len(tables)}")

critical_tables = ['users', 'organizations', 'campaigns', 'leads', 'packages', 'email_sends']
missing_tables = []

for table in critical_tables:
    if table in tables:
        count = db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
        print(f"✅ {table}: {count} rows")
    else:
        print(f"❌ {table}: MISSING")
        missing_tables.append(table)

# STEP 3: Check Campaigns Table Structure (Common Error Source)
print("\n[STEP 3] CAMPAIGNS TABLE STRUCTURE")
print("-" * 80)

if 'campaigns' in tables:
    columns = {col['name']: col for col in inspector.get_columns('campaigns')}
    
    # Check for problematic columns
    critical_columns = ['id', 'name', 'status', 'campaign_type', 'organization_id', 'created_by_id']
    
    for col_name in critical_columns:
        if col_name in columns:
            col = columns[col_name]
            print(f"✅ {col_name}: {col['type']} (nullable: {col['nullable']})")
        else:
            print(f"❌ {col_name}: MISSING - THIS WILL CAUSE 500 ERRORS!")
    
    # Try to query campaigns
    print("\nTesting campaigns query...")
    try:
        result = db.execute(text("SELECT id, name, status FROM campaigns LIMIT 1"))
        print("✅ Can query campaigns.status")
    except Exception as e:
        print(f"❌ Cannot query campaigns.status: {e}")
        print("   THIS IS LIKELY CAUSING THE 500 ERRORS!")
else:
    print("❌ campaigns table doesn't exist!")

# STEP 4: Check Leads Table
print("\n[STEP 4] LEADS TABLE STRUCTURE")
print("-" * 80)

if 'leads' in tables:
    columns = {col['name']: col for col in inspector.get_columns('leads')}
    
    critical_columns = ['id', 'email', 'company_name', 'organization_id']
    
    for col_name in critical_columns:
        if col_name in columns:
            print(f"✅ {col_name}: {columns[col_name]['type']}")
        else:
            print(f"❌ {col_name}: MISSING")
    
    # Try to query leads
    try:
        result = db.execute(text("SELECT COUNT(*) FROM leads")).scalar()
        print(f"✅ Can query leads table: {result} rows")
    except Exception as e:
        print(f"❌ Cannot query leads: {e}")

# STEP 5: Check Organizations Table
print("\n[STEP 5] ORGANIZATIONS TABLE STRUCTURE")
print("-" * 80)

if 'organizations' in tables:
    columns = {col['name']: col for col in inspector.get_columns('organizations')}
    
    critical_columns = ['id', 'name', 'is_active']
    
    for col_name in critical_columns:
        if col_name in columns:
            print(f"✅ {col_name}: {columns[col_name]['type']}")
        else:
            print(f"❌ {col_name}: MISSING")

# STEP 6: Check Alembic Migrations
print("\n[STEP 6] ALEMBIC MIGRATIONS")
print("-" * 80)

if 'alembic_version' in tables:
    try:
        result = db.execute(text("SELECT version_num FROM alembic_version")).scalar()
        print(f"✅ Current migration version: {result}")
        
        # Check if there are pending migrations
        import os
        alembic_dir = "alembic/versions"
        if os.path.exists(alembic_dir):
            migration_files = [f for f in os.listdir(alembic_dir) if f.endswith('.py') and f != '__pycache__']
            print(f"   Total migration files: {len(migration_files)}")
            print(f"   Latest applied: {result}")
        else:
            print("⚠️  No alembic/versions directory found")
    except Exception as e:
        print(f"❌ Error checking migrations: {e}")
else:
    print("❌ alembic_version table missing - migrations not initialized!")

# STEP 7: Test Actual Endpoint Queries
print("\n[STEP 7] SIMULATE ENDPOINT QUERIES")
print("-" * 80)

# Test 1: Get campaigns (like /api/v1/campaigns endpoint)
print("\n[Test 1] GET /api/v1/campaigns simulation")
try:
    from app.models.campaign import Campaign
    from app.models.user import User
    
    # Try to query campaigns like the endpoint does
    campaigns = db.query(Campaign).limit(5).all()
    print(f"✅ Can query Campaign model: {len(campaigns)} campaigns")
    
    if campaigns:
        c = campaigns[0]
        print(f"   Sample: {c.name} (status: {c.status})")
except Exception as e:
    print(f"❌ FAILED to query Campaign model: {e}")
    print(f"   Error type: {type(e).__name__}")
    print(f"   THIS IS CAUSING 500 ERRORS!")
    traceback.print_exc()

# Test 2: Get leads (like /api/v1/leads endpoint)
print("\n[Test 2] GET /api/v1/leads simulation")
try:
    from app.models.lead import Lead
    
    leads = db.query(Lead).limit(5).all()
    print(f"✅ Can query Lead model: {len(leads)} leads")
except Exception as e:
    print(f"❌ FAILED to query Lead model: {e}")
    traceback.print_exc()

# Test 3: Get organizations (like /api/v1/organizations endpoint)
print("\n[Test 3] GET /api/v1/organizations simulation")
try:
    from app.models.organization import Organization
    
    orgs = db.query(Organization).limit(5).all()
    print(f"✅ Can query Organization model: {len(orgs)} organizations")
except Exception as e:
    print(f"❌ FAILED to query Organization model: {e}")
    traceback.print_exc()

# STEP 8: Check for Column Mismatches
print("\n[STEP 8] MODEL vs DATABASE COLUMN MISMATCHES")
print("-" * 80)

# Check Campaign model vs database
print("\n[Campaign Model Check]")
try:
    from app.models.campaign import Campaign
    from sqlalchemy import inspect as sa_inspect
    
    # Get columns from model
    mapper = sa_inspect(Campaign)
    model_columns = set([col.key for col in mapper.columns])
    
    # Get columns from database
    db_columns = set([col['name'] for col in inspector.get_columns('campaigns')])
    
    # Find mismatches
    missing_in_db = model_columns - db_columns
    extra_in_db = db_columns - model_columns
    
    if missing_in_db:
        print(f"❌ Columns in MODEL but MISSING in DATABASE:")
        for col in missing_in_db:
            print(f"   - {col}")
        print("   THIS WILL CAUSE 500 ERRORS!")
    
    if extra_in_db:
        print(f"⚠️  Columns in DATABASE but not in MODEL:")
        for col in extra_in_db:
            print(f"   - {col}")
    
    if not missing_in_db and not extra_in_db:
        print("✅ Campaign model matches database perfectly")
        
except Exception as e:
    print(f"❌ Error checking Campaign model: {e}")

# STEP 9: Summary and Root Cause
print("\n" + "=" * 80)
print("  ROOT CAUSE ANALYSIS")
print("=" * 80)

issues_found = []

if missing_tables:
    issues_found.append(f"Missing tables: {', '.join(missing_tables)}")

# Check if we found the campaigns.status issue
if 'campaigns' in tables:
    columns = [col['name'] for col in inspector.get_columns('campaigns')]
    if 'status' not in columns:
        issues_found.append("campaigns.status column missing")

print("\n🔍 ISSUES FOUND:")
if issues_found:
    for i, issue in enumerate(issues_found, 1):
        print(f"{i}. ❌ {issue}")
else:
    print("✅ No obvious database issues found")
    print("   The problem might be in the code logic or CORS configuration")

print("\n📋 CORS BLOCKING CHAIN:")
print("1. Frontend makes request → Backend endpoint")
print("2. Backend tries to query database")
print("3. ❌ Database query fails (missing column, wrong query, etc.)")
print("4. ❌ Backend throws 500 error")
print("5. ❌ Error handler doesn't add CORS headers")
print("6. ❌ Browser blocks response (no Access-Control-Allow-Origin)")
print("7. ❌ Frontend shows: 'CORS blocked' instead of real error")

print("\n✅ SOLUTION:")
print("1. Fix database issues (add missing columns/tables)")
print("2. Add CORS headers to error responses (already done in main.py)")
print("3. Add try-catch blocks in endpoints")
print("4. Deploy fixes to production")

db.close()

print("\n" + "=" * 80)
print("  INVESTIGATION COMPLETE")
print("=" * 80)
