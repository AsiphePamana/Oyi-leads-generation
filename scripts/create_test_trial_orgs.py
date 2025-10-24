"""
Create test organizations with trial periods for testing Trial Management page
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from datetime import datetime, timezone, timedelta
from app.core.database import SessionLocal
from app.models.organization import Organization
from app.models.user import User, UserRole
from app.models.associations import UserOrganization

def create_test_trial_orgs():
    """Create test organizations with various trial statuses"""
    
    db = SessionLocal()
    
    try:
        # Get a super admin user (or create one)
        admin_user = db.query(User).filter(User.role == UserRole.SUPER_ADMIN).first()
        
        if not admin_user:
            print("❌ No super admin found. Please create a super admin first.")
            return
        
        print(f"🔧 Using admin: {admin_user.email}")
        
        now = datetime.now(timezone.utc)
        
        # Test organizations with different trial statuses
        test_orgs = [
            {
                "name": "Acme Corp - Expiring Soon",
                "website": "https://acme-expiring.com",
                "trial_start_date": now - timedelta(days=27),
                "trial_end_date": now + timedelta(days=3),  # Expires in 3 days
                "is_trial_expired": False
            },
            {
                "name": "TechStart Inc - Active Trial",
                "website": "https://techstart.com",
                "trial_start_date": now - timedelta(days=10),
                "trial_end_date": now + timedelta(days=20),  # Expires in 20 days
                "is_trial_expired": False
            },
            {
                "name": "Beta Solutions - Just Started",
                "website": "https://betasolutions.com",
                "trial_start_date": now - timedelta(days=1),
                "trial_end_date": now + timedelta(days=29),  # Expires in 29 days
                "is_trial_expired": False
            },
            {
                "name": "Expired Co - Trial Ended",
                "website": "https://expired-co.com",
                "trial_start_date": now - timedelta(days=45),
                "trial_end_date": now - timedelta(days=15),  # Expired 15 days ago
                "is_trial_expired": True
            },
            {
                "name": "Critical Alert Corp",
                "website": "https://critical-alert.com",
                "trial_start_date": now - timedelta(days=29),
                "trial_end_date": now + timedelta(days=1),  # Expires tomorrow!
                "is_trial_expired": False
            },
            {
                "name": "GrowthHack Ltd - Mid Trial",
                "website": "https://growthhack.com",
                "trial_start_date": now - timedelta(days=15),
                "trial_end_date": now + timedelta(days=15),  # Halfway through
                "is_trial_expired": False
            }
        ]
        
        created_count = 0
        
        for org_data in test_orgs:
            # Check if organization already exists
            existing = db.query(Organization).filter(
                Organization.name == org_data["name"]
            ).first()
            
            if existing:
                print(f"  ⏭️  Skipping {org_data['name']} (already exists)")
                continue
            
            # Create organization
            org = Organization(
                name=org_data["name"],
                website=org_data["website"],
                trial_start_date=org_data["trial_start_date"],
                trial_end_date=org_data["trial_end_date"],
                is_trial_expired=org_data["is_trial_expired"],
                is_active=True,
                lead_generation_limit=10000,
                email_sending_limit=50000
            )
            
            db.add(org)
            db.flush()  # Get the ID
            
            # Link admin to organization
            user_org = UserOrganization(
                user_id=admin_user.id,
                organization_id=org.id,
                role="admin"
            )
            db.add(user_org)
            
            created_count += 1
            
            # Calculate days remaining
            if not org.is_trial_expired:
                days_remaining = (org.trial_end_date - now).days
                print(f"  ✅ Created: {org.name} (expires in {days_remaining} days)")
            else:
                days_ago = (now - org.trial_end_date).days
                print(f"  ✅ Created: {org.name} (expired {days_ago} days ago)")
        
        db.commit()
        
        print(f"\n🎉 Success! Created {created_count} test organizations")
        
        # Summary
        print("\n" + "="*60)
        print("TRIAL ORGANIZATIONS SUMMARY")
        print("="*60)
        
        active = db.query(Organization).filter(
            Organization.trial_end_date.isnot(None),
            Organization.is_trial_expired == False
        ).count()
        
        expired = db.query(Organization).filter(
            Organization.is_trial_expired == True
        ).count()
        
        expiring_soon = 0
        all_orgs = db.query(Organization).filter(
            Organization.trial_end_date.isnot(None),
            Organization.is_trial_expired == False
        ).all()
        
        for org in all_orgs:
            days = (org.trial_end_date - now).days
            if 0 < days <= 30:
                expiring_soon += 1
        
        print(f"\n📊 Active Trials: {active}")
        print(f"📊 Expired Trials: {expired}")
        print(f"⏰ Expiring Soon (30 days): {expiring_soon}")
        
        print("\n💡 Next Steps:")
        print("  1. Refresh your browser: Ctrl+Shift+R")
        print("  2. Navigate to Trial Management page")
        print("  3. You should now see the test organizations!")
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("\n🚀 Creating Test Trial Organizations")
    print("="*60)
    create_test_trial_orgs()
