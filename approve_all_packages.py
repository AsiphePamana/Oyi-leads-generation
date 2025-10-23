#!/usr/bin/env python3
"""Approve all pending package requests and assign packages to users"""

from app.core.database import SessionLocal
from app.models.user import User
from app.models.package_request import PackageRequest, RequestStatus
from app.models.package import Package
from app.models.organization import Organization
from app.models.associations import UserOrganization

def approve_all_packages():
    """Approve all pending package requests"""
    db = SessionLocal()
    try:
        # Get all pending package requests
        pending_requests = db.query(PackageRequest).filter(
            PackageRequest.status == RequestStatus.PENDING
        ).all()
        
        print(f"\n📋 Found {len(pending_requests)} pending package requests\n")
        
        for request in pending_requests:
            user = db.query(User).filter(User.id == request.user_id).first()
            package = db.query(Package).filter(Package.id == request.package_id).first()
            
            if not user or not package:
                print(f"❌ Skipping request {request.id} - user or package not found")
                continue
            
            print(f"Processing: {user.email} → {package.display_name}")
            
            # Get or create user's organization
            user_org = db.query(UserOrganization).filter(
                UserOrganization.user_id == user.id
            ).first()
            
            if user_org:
                # User has organization, update it with package
                org = db.query(Organization).filter(
                    Organization.id == user_org.organization_id
                ).first()
                
                if org:
                    org.package_id = package.id
                    print(f"  ✅ Updated organization '{org.name}' with package")
            else:
                # User doesn't have organization, create one
                org_name = user.company_name or f"{user.first_name}'s Organization"
                new_org = Organization(
                    name=org_name,
                    package_id=package.id
                )
                db.add(new_org)
                db.flush()
                
                # Link user to organization
                from app.models.associations import OrganizationRole
                user_org = UserOrganization(
                    user_id=user.id,
                    organization_id=new_org.id,
                    role=OrganizationRole.OWNER
                )
                db.add(user_org)
                print(f"  ✅ Created organization '{org_name}' with package")
            
            # Approve the request
            request.status = RequestStatus.APPROVED
            from datetime import datetime, timezone
            request.reviewed_at = datetime.now(timezone.utc)
            
            print(f"  ✅ Approved package request\n")
        
        db.commit()
        print(f"✅ All package requests approved!\n")
        
        # Show summary
        print("📊 Summary:")
        all_users = db.query(User).all()
        for user in all_users:
            user_org = db.query(UserOrganization).filter(
                UserOrganization.user_id == user.id
            ).first()
            
            if user_org:
                org = db.query(Organization).filter(
                    Organization.id == user_org.organization_id
                ).first()
                
                if org and org.package_id:
                    package = db.query(Package).filter(Package.id == org.package_id).first()
                    print(f"  ✅ {user.email} → {package.display_name if package else 'Unknown'}")
                else:
                    print(f"  ⚠️  {user.email} → No package assigned")
            else:
                print(f"  ⚠️  {user.email} → No organization")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    approve_all_packages()
