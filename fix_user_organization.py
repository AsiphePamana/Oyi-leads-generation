#!/usr/bin/env python3
"""Fix user organization assignment"""

from app.core.database import SessionLocal
from app.models.user import User
from app.models.organization import Organization
from app.models.associations import UserOrganization, OrganizationRole
from app.models.lead import Lead

def fix_user_organization():
    """Move billy@sics.co.za to the organization with real leads"""
    db = SessionLocal()
    try:
        # Get billy's user
        billy = db.query(User).filter(User.email == "billy@sics.co.za").first()
        
        if not billy:
            print("❌ User billy@sics.co.za not found")
            return
        
        print(f"👤 User: {billy.email} (ID: {billy.id})")
        print(f"   Name: {billy.first_name} {billy.last_name}")
        
        # Get organization with most leads (bread)
        bread_org = db.query(Organization).filter(Organization.name == "bread").first()
        
        if not bread_org:
            print("❌ Organization 'bread' not found")
            return
        
        # Count leads
        lead_count = db.query(Lead).filter(Lead.organization_id == bread_org.id).count()
        print(f"\n🏢 Target Organization: {bread_org.name} (ID: {bread_org.id})")
        print(f"   Leads: {lead_count}")
        
        # Check if billy is already in this organization
        existing = db.query(UserOrganization).filter(
            UserOrganization.user_id == billy.id,
            UserOrganization.organization_id == bread_org.id
        ).first()
        
        if existing:
            print(f"\n✅ User is already in this organization (Role: {existing.role})")
        else:
            # Add billy to bread organization
            new_user_org = UserOrganization(
                user_id=billy.id,
                organization_id=bread_org.id,
                role=OrganizationRole.MEMBER
            )
            db.add(new_user_org)
            print(f"\n✅ Added user to organization as MEMBER")
        
        # Show all of billy's organizations
        print(f"\n📊 User's Organizations:")
        user_orgs = db.query(UserOrganization).filter(
            UserOrganization.user_id == billy.id
        ).all()
        
        for uo in user_orgs:
            org = db.query(Organization).filter(Organization.id == uo.organization_id).first()
            leads = db.query(Lead).filter(Lead.organization_id == org.id).count()
            print(f"   - {org.name} (ID: {org.id}) - {leads} leads - Role: {uo.role}")
        
        db.commit()
        print(f"\n✅ Done! User can now access organization with real leads.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    fix_user_organization()
