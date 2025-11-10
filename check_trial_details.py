#!/usr/bin/env python3
"""
Check detailed trial information for organizations with trial dates
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.models.organization import Organization
from datetime import datetime, timezone

db = SessionLocal()

print("\n" + "="*70)
print("  🔍 DETAILED TRIAL ANALYSIS")
print("="*70)

# Get organizations with trial dates
orgs_with_trials = db.query(Organization).filter(
    Organization.trial_start_date.isnot(None)
).all()

print(f"\n📊 Organizations with Trial Dates: {len(orgs_with_trials)}\n")

now = datetime.now(timezone.utc)

for org in orgs_with_trials:
    print(f"\n{'='*70}")
    print(f"Organization: {org.name} (ID: {org.id})")
    print(f"{'='*70}")
    print(f"Package ID: {org.package_id}")
    print(f"Trial Start: {org.trial_start_date}")
    print(f"Trial End: {org.trial_end_date}")
    print(f"Is Trial Expired Flag: {org.is_trial_expired}")
    
    if org.trial_end_date:
        days_remaining = (org.trial_end_date - now).days
        print(f"Days Remaining: {days_remaining}")
        
        if days_remaining > 0:
            print(f"✅ STATUS: ACTIVE (expires in {days_remaining} days)")
        elif days_remaining == 0:
            print(f"⏰ STATUS: EXPIRING TODAY")
        else:
            print(f"❌ STATUS: EXPIRED ({abs(days_remaining)} days ago)")
    
    # Check what queries would match this org
    print(f"\nQuery Matches:")
    
    # Active trials query
    if org.trial_end_date and not org.is_trial_expired:
        if org.trial_end_date > now:
            print(f"  ✅ Matches 'Active Trials' query")
        else:
            print(f"  ⚠️  Should be expired but is_trial_expired=False")
    
    # Expired trials query  
    if org.is_trial_expired:
        print(f"  ✅ Matches 'Expired Trials' query")
    
    # Expiring soon query (next 30 days)
    if org.trial_end_date and not org.is_trial_expired:
        delta_days = (org.trial_end_date - now).days
        if 0 < delta_days <= 30:
            print(f"  ✅ Matches 'Expiring Soon (30 days)' query")

print("\n" + "="*70)
print("  🎯 DASHBOARD QUERY SIMULATION")
print("="*70)

# Simulate dashboard queries
active = db.query(Organization).filter(
    Organization.trial_end_date.isnot(None),
    Organization.is_trial_expired == False
).all()

expired = db.query(Organization).filter(
    Organization.is_trial_expired == True
).all()

print(f"\nActive Trials Query Results: {len(active)}")
for org in active:
    days_left = (org.trial_end_date - now).days if org.trial_end_date else None
    print(f"  - {org.name}: {days_left} days remaining")

print(f"\nExpired Trials Query Results: {len(expired)}")
for org in expired:
    print(f"  - {org.name}")

# Check for stale trials (trial_end_date passed but flag not set)
stale = db.query(Organization).filter(
    Organization.trial_end_date.isnot(None),
    Organization.trial_end_date < now,
    Organization.is_trial_expired == False
).all()

if stale:
    print(f"\n⚠️  STALE TRIALS DETECTED: {len(stale)}")
    print("These should be marked as expired but aren't:")
    for org in stale:
        days_ago = (now - org.trial_end_date).days
        print(f"  - {org.name}: expired {days_ago} days ago")

print("\n" + "="*70)

db.close()
