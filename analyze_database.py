#!/usr/bin/env python3
"""
Analyze database structure and identify missing tables/columns
"""

from app.core.database import SessionLocal
from sqlalchemy import inspect, text
import sys

db = SessionLocal()

print("=" * 80)
print("  DATABASE STRUCTURE ANALYSIS")
print("=" * 80)

# Get all tables
inspector = inspect(db.bind)
tables = inspector.get_table_names()

print(f"\n✅ Total tables in database: {len(tables)}")
print("\nExisting tables:")
for table in sorted(tables):
    print(f"  ✓ {table}")

# Expected tables based on models
expected_tables = [
    'users',
    'organizations', 
    'packages',
    'subscriptions',
    'leads',
    'campaigns',
    'email_templates',
    'email_sends',
    'api_keys',
    'webhooks',
    'package_requests',
    'trial_requests'
]

print("\n" + "=" * 80)
print("  MISSING TABLES CHECK")
print("=" * 80)

missing_tables = []
for table in expected_tables:
    if table not in tables:
        missing_tables.append(table)
        print(f"  ❌ {table} - MISSING")
    else:
        print(f"  ✅ {table} - EXISTS")

# Check row counts for existing tables
print("\n" + "=" * 80)
print("  TABLE ROW COUNTS")
print("=" * 80)

for table in sorted(tables):
    try:
        count = db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
        status = "✅" if count > 0 else "⚠️ "
        print(f"  {status} {table}: {count} rows")
    except Exception as e:
        print(f"  ❌ {table}: Error - {str(e)[:50]}")

# Check specific table structures
print("\n" + "=" * 80)
print("  CRITICAL TABLES COLUMN CHECK")
print("=" * 80)

critical_tables = {
    'campaigns': ['id', 'name', 'status', 'campaign_type', 'created_at'],
    'packages': ['id', 'name', 'display_name', 'price_monthly', 'is_active'],
    'users': ['id', 'email', 'role', 'is_active', 'password_hash']
}

for table_name, expected_columns in critical_tables.items():
    if table_name in tables:
        print(f"\n{table_name}:")
        columns = [col['name'] for col in inspector.get_columns(table_name)]
        
        for col in expected_columns:
            if col in columns:
                print(f"  ✅ {col}")
            else:
                print(f"  ❌ {col} - MISSING!")
        
        # Show all columns
        print(f"  All columns ({len(columns)}): {', '.join(columns[:10])}")
        if len(columns) > 10:
            print(f"    ... and {len(columns) - 10} more")
    else:
        print(f"\n{table_name}: ❌ TABLE MISSING")

# Check for campaigns.status specifically
print("\n" + "=" * 80)
print("  CAMPAIGNS TABLE DETAILED CHECK")
print("=" * 80)

if 'campaigns' in tables:
    columns = inspector.get_columns('campaigns')
    print(f"\nTotal columns: {len(columns)}")
    
    has_status = False
    for col in columns:
        if col['name'] == 'status':
            has_status = True
            print(f"\n✅ 'status' column EXISTS")
            print(f"   Type: {col['type']}")
            print(f"   Nullable: {col['nullable']}")
            print(f"   Default: {col.get('default', 'None')}")
            break
    
    if not has_status:
        print("\n❌ 'status' column MISSING!")
        print("   This is causing the 500 error!")
        print("\n   FIX: Run this SQL on production database:")
        print("   ALTER TABLE campaigns ADD COLUMN status VARCHAR(50) DEFAULT 'draft';")
else:
    print("\n❌ campaigns table doesn't exist!")

# Check users for super admin
print("\n" + "=" * 80)
print("  SUPER ADMIN CHECK")
print("=" * 80)

if 'users' in tables:
    try:
        from app.models.user import User, UserRole
        super_admins = db.query(User).filter(User.role == UserRole.SUPER_ADMIN).all()
        
        if super_admins:
            print(f"\n✅ Found {len(super_admins)} super admin(s):")
            for admin in super_admins:
                print(f"   - {admin.email} ({admin.first_name} {admin.last_name})")
        else:
            print("\n❌ No super admins found!")
            print("   Run: python setup_super_admin.py")
    except Exception as e:
        print(f"\n❌ Error checking super admins: {e}")
else:
    print("\n❌ users table doesn't exist!")

# Check packages
print("\n" + "=" * 80)
print("  PACKAGES CHECK")
print("=" * 80)

if 'packages' in tables:
    try:
        from app.models.package import Package
        packages = db.query(Package).all()
        
        if packages:
            print(f"\n✅ Found {len(packages)} package(s):")
            for pkg in packages:
                print(f"   - {pkg.display_name}: ${pkg.price_monthly}/month")
        else:
            print("\n⚠️  No packages found!")
            print("   Run: python seed_default_packages.py")
    except Exception as e:
        print(f"\n❌ Error checking packages: {e}")
else:
    print("\n❌ packages table doesn't exist!")

# Summary
print("\n" + "=" * 80)
print("  SUMMARY & RECOMMENDATIONS")
print("=" * 80)

issues = []

if missing_tables:
    issues.append(f"Missing tables: {', '.join(missing_tables)}")
    print(f"\n❌ Missing {len(missing_tables)} tables")
    print("   FIX: Run database migrations")
    print("   Command: alembic upgrade head")

if 'campaigns' in tables:
    columns = [col['name'] for col in inspector.get_columns('campaigns')]
    if 'status' not in columns:
        issues.append("campaigns.status column missing")
        print("\n❌ campaigns.status column missing")
        print("   FIX: Add the column manually or via migration")

if not issues:
    print("\n✅ Database structure looks good!")
else:
    print(f"\n❌ Found {len(issues)} issue(s) that need fixing")

db.close()

print("\n" + "=" * 80)
