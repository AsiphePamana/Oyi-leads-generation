#!/usr/bin/env python3
"""
Check current state of trial data in database
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.models.organization import Organization
from app.models.package import Package

db = SessionLocal()

print("\n" + "="*70)
print("  🔍 DATABASE TRIAL DATA AUDIT")
print("="*70)

# Total organizations
total_orgs = db.query(Organization).count()
print(f"\n📊 Total Organizations: {total_orgs}")

# Organizations with trial dates
orgs_with_trial_dates = db.query(Organization).filter(
    Organization.trial_start_date.isnot(None)
).count()
print(f"📅 Organizations with trial_start_date set: {orgs_with_trial_dates}")

orgs_with_end_dates = db.query(Organization).filter(
    Organization.trial_end_date.isnot(None)
).count()
print(f"📅 Organizations with trial_end_date set: {orgs_with_end_dates}")

# Organizations with packages
orgs_with_packages = db.query(Organization).filter(
    Organization.package_id.isnot(None)
).count()
print(f"📦 Organizations with package_id assigned: {orgs_with_packages}")

# Active trials
active_trials = db.query(Organization).filter(
    Organization.trial_end_date.isnot(None),
    Organization.is_trial_expired == False
).count()
print(f"✅ Active trials (dashboard query): {active_trials}")

# Expired trials
expired_trials = db.query(Organization).filter(
    Organization.is_trial_expired == True
).count()
print(f"❌ Expired trials: {expired_trials}")

# Trial packages available
trial_packages = db.query(Package).filter(
    Package.is_trial == True,
    Package.is_active == True
).all()
print(f"\n📦 Trial Packages Available: {len(trial_packages)}")
for pkg in trial_packages:
    print(f"   - {pkg.display_name} ({pkg.trial_duration_days} days)")

# Sample organizations (first 5)
print(f"\n📋 Sample Organizations:")
orgs = db.query(Organization).limit(5).all()
for org in orgs:
    print(f"\n   Organization: {org.name} (ID: {org.id})")
    print(f"   - Package ID: {org.package_id}")
    print(f"   - Trial Start: {org.trial_start_date}")
    print(f"   - Trial End: {org.trial_end_date}")
    print(f"   - Trial Expired: {org.is_trial_expired}")

print("\n" + "="*70)
print("  🎯 CONCLUSION")
print("="*70)

if orgs_with_trial_dates == 0:
    print("\n❌ ROOT CAUSE CONFIRMED:")
    print("   NO organizations have trial dates set!")
    print("   This explains why dashboard shows all zeros.")
    print("\n💡 SOLUTION NEEDED:")
    print("   Users need to be assigned trial packages at registration,")
    print("   OR users must select a package before using the system.")
else:
    print(f"\n✅ {orgs_with_trial_dates} organizations have trial dates")
    print("   Dashboard should show data. If not, there may be another issue.")

db.close()
