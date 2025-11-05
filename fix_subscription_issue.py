#!/usr/bin/env python3
"""
Fix Subscription/Quota Issue
Diagnose and fix users who have approved packages but no access
"""

from app.core.database import SessionLocal
from app.models.user import User
from app.models.organization import Organization
from app.models.package import Package
from app.models.package_request import PackageRequest, RequestStatus
from sqlalchemy import and_

db = SessionLocal()

print("=" * 80)
print("  SUBSCRIPTION ISSUE DIAGNOSIS & FIX")
print("=" * 80)

# Find all approved package requests
print("\n[STEP 1] Finding approved package requests...")
approved_requests = db.query(PackageRequest).filter(
    PackageRequest.status == RequestStatus.APPROVED
).all()

print(f"Found {len(approved_requests)} approved requests")

for req in approved_requests:
    print(f"\n{'='*80}")
    print(f"Request #{req.id}")
    print(f"User: {req.user.email}")
    print(f"Package: {req.package.display_name}")
    print(f"Approved at: {req.reviewed_at}")
    
    # Get user's organization
    user = req.user
    if not user.user_organizations or len(user.user_organizations) == 0:
        print(f"❌ User has NO organization!")
        continue
    
    user_org = user.user_organizations[0]
    org = user_org.organization
    
    print(f"\nOrganization: {org.name} (ID: {org.id})")
    print(f"  Package ID: {org.package_id}")
    print(f"  Lead Limit: {org.lead_generation_limit}")
    print(f"  Email Limit: {org.email_sending_limit}")
    
    # Check if package is assigned
    if org.package_id != req.package_id:
        print(f"\n❌ ISSUE: Organization package_id ({org.package_id}) != Request package_id ({req.package_id})")
        print(f"   Fixing...")
        
        org.package_id = req.package_id
        org.lead_generation_limit = req.package.lead_generation_limit
        org.email_sending_limit = req.package.email_sending_limit
        
        db.commit()
        print(f"✅ Fixed! Package assigned and quotas updated")
    
    # Check if quotas are set correctly
    elif org.lead_generation_limit != req.package.lead_generation_limit:
        print(f"\n❌ ISSUE: Organization lead limit ({org.lead_generation_limit}) != Package limit ({req.package.lead_generation_limit})")
        print(f"   Fixing...")
        
        org.lead_generation_limit = req.package.lead_generation_limit
        org.email_sending_limit = req.package.email_sending_limit
        
        db.commit()
        print(f"✅ Fixed! Quotas updated")
    
    else:
        print(f"\n✅ Everything looks correct!")
    
    # Show package details
    package = req.package
    print(f"\nPackage Details:")
    print(f"  Name: {package.display_name}")
    print(f"  Lead Limit: {package.lead_generation_limit}")
    print(f"  Email Limit: {package.email_sending_limit}")
    print(f"  Google Maps: {package.allow_google_maps}")
    print(f"  LinkedIn: {package.allow_linkedin}")
    print(f"  Facebook: {package.allow_facebook}")

# Now check all organizations to find any with approved packages but 0 quotas
print(f"\n{'='*80}")
print("[STEP 2] Checking all organizations for quota issues...")

orgs_with_packages = db.query(Organization).filter(
    Organization.package_id.isnot(None)
).all()

print(f"Found {len(orgs_with_packages)} organizations with packages")

issues_found = 0
for org in orgs_with_packages:
    if org.lead_generation_limit == 0 or org.lead_generation_limit is None:
        issues_found += 1
        print(f"\n❌ ISSUE: {org.name} (ID: {org.id})")
        print(f"   Package ID: {org.package_id}")
        print(f"   Lead Limit: {org.lead_generation_limit}")
        
        # Get the package and fix
        package = db.query(Package).filter(Package.id == org.package_id).first()
        if package:
            print(f"   Package: {package.display_name}")
            print(f"   Package Lead Limit: {package.lead_generation_limit}")
            print(f"   Fixing...")
            
            org.lead_generation_limit = package.lead_generation_limit
            org.email_sending_limit = package.email_sending_limit
            
            db.commit()
            print(f"✅ Fixed!")

if issues_found == 0:
    print("\n✅ No issues found!")

# Summary
print(f"\n{'='*80}")
print("  SUMMARY")
print(f"{'='*80}")
print(f"Approved requests checked: {len(approved_requests)}")
print(f"Organizations with packages: {len(orgs_with_packages)}")
print(f"Issues found and fixed: {issues_found}")

# Show current state
print(f"\n{'='*80}")
print("  CURRENT STATE")
print(f"{'='*80}")

for req in approved_requests:
    user = req.user
    if user.user_organizations and len(user.user_organizations) > 0:
        org = user.user_organizations[0].organization
        print(f"\n{user.email}:")
        print(f"  Organization: {org.name}")
        print(f"  Package: {req.package.display_name}")
        print(f"  Lead Quota: {org.lead_generation_limit}")
        print(f"  Email Quota: {org.email_sending_limit}")
        print(f"  Status: {'✅ Active' if org.lead_generation_limit > 0 else '❌ No Access'}")

db.close()

print(f"\n{'='*80}")
print("  ✅ DIAGNOSIS COMPLETE")
print(f"{'='*80}")
print("\nIf users still can't access features:")
print("1. Check if they're logged into the correct organization")
print("2. Verify the frontend is calling /api/v1/scraping/quota")
print("3. Check browser console for errors")
print("4. Clear browser cache and reload")
