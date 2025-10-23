#!/usr/bin/env python3
"""Check user data and organizations"""

from app.core.database import SessionLocal
from app.models.user import User
from app.models.organization import Organization
from app.models.associations import UserOrganization
from app.models.lead import Lead

def check_user_data(email: str):
    """Check all data for a specific user"""
    db = SessionLocal()
    try:
        # Get user
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            print(f"❌ User not found: {email}")
            return
        
        print(f"\n👤 User: {user.email}")
        print(f"   Name: {user.first_name} {user.last_name}")
        print(f"   Company: {user.company_name}")
        print(f"   Role: {user.role}")
        print(f"   Active: {user.is_active}")
        
        # Get user's organizations
        user_orgs = db.query(UserOrganization).filter(
            UserOrganization.user_id == user.id
        ).all()
        
        print(f"\n🏢 Organizations ({len(user_orgs)}):")
        for user_org in user_orgs:
            org = db.query(Organization).filter(
                Organization.id == user_org.organization_id
            ).first()
            
            if org:
                print(f"\n   Organization: {org.name}")
                print(f"   ID: {org.id}")
                print(f"   Role: {user_org.role}")
                
                # Get leads for this organization
                leads = db.query(Lead).filter(
                    Lead.organization_id == org.id
                ).all()
                
                print(f"   Leads: {len(leads)}")
                
                if leads:
                    print(f"\n   Recent Leads:")
                    for lead in leads[:5]:
                        name = f"{lead.first_name} {lead.last_name}"
                        print(f"     - {name} ({lead.company or 'No company'}) - {lead.status}")
        
        # Check if user has leads in other organizations
        print(f"\n\n🔍 Checking all organizations for leads...")
        all_orgs = db.query(Organization).all()
        
        for org in all_orgs:
            leads = db.query(Lead).filter(
                Lead.organization_id == org.id
            ).all()
            
            if leads:
                print(f"\n   📊 Organization: {org.name} (ID: {org.id})")
                print(f"      Total Leads: {len(leads)}")
                print(f"      Leads:")
                for lead in leads[:10]:
                    name = f"{lead.first_name} {lead.last_name}"
                    print(f"        - {name} ({lead.email}) - {lead.company or 'No company'} - {lead.status}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python check_user_data.py <email>")
        print("\nExample: python check_user_data.py billy@sics.co.za")
        sys.exit(1)
    
    email = sys.argv[1]
    check_user_data(email)
