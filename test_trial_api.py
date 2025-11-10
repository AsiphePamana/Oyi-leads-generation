#!/usr/bin/env python3
"""
Test trial API endpoints to see actual responses
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.api.v1.trials import router
from app.models.organization import Organization
import json

# Simulate the stats endpoint logic
db = SessionLocal()

print("\n" + "="*70)
print("  🧪 TRIAL API RESPONSE SIMULATION")
print("="*70)

# Copy exact logic from app/api/v1/trials.py lines 120-153
active_trials = db.query(Organization).filter(
    Organization.trial_end_date.isnot(None),
    Organization.is_trial_expired == False
).count()

expired_trials = db.query(Organization).filter(
    Organization.is_trial_expired == True
).count()

from app.services.trial_service import trial_service
expiring_soon = len(trial_service.get_expiring_trials(db, 3))

total_trials = db.query(Organization).filter(
    Organization.trial_start_date.isnot(None)
).count()

converted = db.query(Organization).filter(
    Organization.trial_start_date.isnot(None),
    Organization.package_id.isnot(None),
    Organization.is_trial_expired == False
).count()

conversion_rate = round((converted / total_trials * 100), 1) if total_trials > 0 else 0

response = {
    "success": True,
    "active_trials": active_trials,
    "expired_trials": expired_trials,
    "expiring_soon": expiring_soon,
    "total_conversions": converted,
    "conversion_rate": conversion_rate
}

print("\n📡 API Response (/super-admin/trials/stats):")
print(json.dumps(response, indent=2))

print("\n" + "="*70)
print("  🔍 ANALYSIS")
print("="*70)

if expired_trials > 0:
    print(f"\n✅ API returns expired_trials = {expired_trials}")
    print(f"   This is CORRECT!")
    print(f"\n⚠️  If dashboard shows '0', the problem is in:")
    print(f"   - Frontend not receiving the response")
    print(f"   - Frontend parsing response incorrectly")
    print(f"   - Browser console errors")
    print(f"   - CORS or network issues")
else:
    print(f"\n❌ API returns expired_trials = 0")
    print(f"   But database has 2 expired organizations!")
    print(f"   Problem is in the API query logic")

db.close()
