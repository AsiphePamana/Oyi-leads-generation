#!/usr/bin/env python3
"""
Fix User Quotas - Simple version for Render Shell
Run this on Render Shell to fix approved users with 0 quota
"""

import sys
sys.path.insert(0, '/app')

from app.core.database import SessionLocal
from app.models.user import User
from app.models.organization import Organization
from app.models.package import Package
from app.models.package_request import PackageRequest, RequestStatus

print("=" * 80)
print("  FIXING USER QUOTAS")
print("=" * 80)

db = SessionLocal()

try:
    # Find all approved package requests
    print("\n[STEP 1] Finding approved package requests...")
    approved_requests = db.query(PackageRequest).filter(
        PackageRequest.status == RequestStatus.APPROVED
    ).all()
    
    print(f"✅ Found {len(approved_requests)} approved requests")
    
    fixed_count = 0
    
    for req in approved_requests:
        print(f"\n{'='*80}")
        print(f"Request #{req.id}")
        print(f"User: {req.user.email}")
        print(f"Package: {req.package.display_name}")
        
        # Get user's organization
        user = req.user
        if not user.user_organizations or len(user.user_organizations) == 0:
            print(f"❌ User has NO organization!")
            continue
        
        user_org = user.user_organizations[0]
        org = user_org.organization
        
        print(f"Organization: {org.name} (ID: {org.id})")
        print(f"  Current Package ID: {org.package_id}")
        print(f"  Current Lead Limit: {org.lead_generation_limit}")
        print(f"  Current Email Limit: {org.email_sending_limit}")
        
        # Check if needs fixing
        needs_fix = False
        
        if org.package_id != req.package_id:
            print(f"  ❌ Package ID mismatch!")
            needs_fix = True
        
        if org.lead_generation_limit != req.package.lead_generation_limit:
            print(f"  ❌ Lead limit mismatch! Should be {req.package.lead_generation_limit}")
            needs_fix = True
        
        if org.email_sending_limit != req.package.email_sending_limit:
            print(f"  ❌ Email limit mismatch! Should be {req.package.email_sending_limit}")
            needs_fix = True
        
        if needs_fix:
            print(f"\n  🔧 Fixing...")
            org.package_id = req.package_id
            org.lead_generation_limit = req.package.lead_generation_limit
            org.email_sending_limit = req.package.email_sending_limit
            db.commit()
            fixed_count += 1
            print(f"  ✅ FIXED!")
            print(f"     Package ID: {org.package_id}")
            print(f"     Lead Limit: {org.lead_generation_limit}")
            print(f"     Email Limit: {org.email_sending_limit}")
        else:
            print(f"  ✅ Already correct!")
    
    print(f"\n{'='*80}")
    print(f"  SUMMARY")
    print(f"{'='*80}")
    print(f"Approved requests: {len(approved_requests)}")
    print(f"Fixed: {fixed_count}")
    print(f"\n✅ DONE!")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
