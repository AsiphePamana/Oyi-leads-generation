#!/usr/bin/env python3
"""Assign Free Trial package to all users"""

from app.core.database import SessionLocal
from app.models.user import User
from app.models.package import Package
from app.models.organization import Organization
from app.models.associations import UserOrganization, OrganizationRole

def assign_packages_to_all():
    """Assign Free Trial package to all users without packages"""
    db = SessionLocal()
    try:
        # Get Free Trial package
        free_trial = db.query(Package).filter(Package.name == "free_trial").first()
        
        if not free_trial:
            print("❌ Free Trial package not found!")
            return
        
        print(f"✅ Found package: {free_trial.display_name}\n")
        
        # Get all users
        all_users = db.query(User).all()
        
        print(f"📋 Processing {len(all_users)} users:\n")
        
        for user in all_users:
            print(f"Processing: {user.email}")
            
            # Check if user has organization
            user_org = db.query(UserOrganization).filter(
                UserOrganization.user_id == user.id
            ).first()
            
            if user_org:
                # User has organization
                org = db.query(Organization).filter(
                    Organization.id == user_org.organization_id
                ).first()
                
                if org:
                    if org.package_id:
                        package = db.query(Package).filter(Package.id == org.package_id).first()
                        print(f"  ✅ Already has: {package.display_name if package else 'Unknown'}")
                    else:
                        # Assign package to organization
                        org.package_id = free_trial.id
                        print(f"  ✅ Assigned: {free_trial.display_name}")
                else:
                    print(f"  ⚠️  Organization not found")
            else:
                # User doesn't have organization, create one
                org_name = user.company_name or f"{user.first_name}'s Organization"
                new_org = Organization(
                    name=org_name,
                    package_id=free_trial.id
                )
                db.add(new_org)
                db.flush()
                
                # Link user to organization
                user_org = UserOrganization(
                    user_id=user.id,
                    organization_id=new_org.id,
                    role=OrganizationRole.OWNER
                )
                db.add(user_org)
                print(f"  ✅ Created organization '{org_name}' with {free_trial.display_name}")
            
            print()
        
        db.commit()
        print(f"✅ All users now have packages!\n")
        
        # Show final summary
        print("📊 Final Summary:")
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
                    print(f"  ✅ {user.email}")
                    print(f"     Organization: {org.name}")
                    print(f"     Package: {package.display_name if package else 'Unknown'}")
                else:
                    print(f"  ❌ {user.email} → No package")
            else:
                print(f"  ❌ {user.email} → No organization")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    assign_packages_to_all()
