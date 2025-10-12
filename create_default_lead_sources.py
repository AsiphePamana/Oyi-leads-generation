#!/usr/bin/env python3
"""
Create default lead sources for organizations
"""
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.lead_source import LeadSource, SourceType
from app.models.organization import Organization
from app.models.user import User

def create_default_lead_sources():
    """Create default lead sources for all organizations"""
    
    db = next(get_db())
    
    try:
        # Get all organizations
        organizations = db.query(Organization).filter(Organization.is_active == True).all()
        
        # Default lead sources to create
        default_sources = [
            {
                "name": "Website Contact Form",
                "type": SourceType.WEBSITE,
                "description": "Leads from website contact form submissions"
            },
            {
                "name": "Google Ads",
                "type": SourceType.ADVERTISEMENT,
                "description": "Leads from Google Ads campaigns"
            },
            {
                "name": "LinkedIn",
                "type": SourceType.SOCIAL_MEDIA,
                "description": "Leads from LinkedIn outreach and connections"
            },
            {
                "name": "Email Campaign",
                "type": SourceType.EMAIL_CAMPAIGN,
                "description": "Leads from email marketing campaigns"
            },
            {
                "name": "Referral",
                "type": SourceType.REFERRAL,
                "description": "Leads referred by existing customers or partners"
            },
            {
                "name": "Cold Outreach",
                "type": SourceType.COLD_OUTREACH,
                "description": "Leads from cold calling and cold emailing"
            },
            {
                "name": "Trade Show",
                "type": SourceType.TRADE_SHOW,
                "description": "Leads collected at trade shows and events"
            },
            {
                "name": "Organic Search",
                "type": SourceType.SEARCH_ENGINE,
                "description": "Leads from organic search engine results"
            }
        ]
        
        created_count = 0
        
        for org in organizations:
            print(f"\n📊 Creating lead sources for organization: {org.name}")
            
            # Get the first admin/owner user for this organization
            from app.models.associations import UserOrganization
            admin_user = db.query(User).join(UserOrganization).filter(
                UserOrganization.organization_id == org.id,
                User.is_active == True
            ).first()
            
            if not admin_user:
                print(f"⚠️  No active users found for organization {org.name}, skipping...")
                continue
            
            for source_data in default_sources:
                # Check if source already exists
                existing_source = db.query(LeadSource).filter(
                    LeadSource.organization_id == org.id,
                    LeadSource.name == source_data["name"]
                ).first()
                
                if existing_source:
                    print(f"   ⏭️  {source_data['name']} already exists")
                    continue
                
                # Create new lead source
                lead_source = LeadSource(
                    name=source_data["name"],
                    type=source_data["type"],
                    description=source_data["description"],
                    organization_id=org.id,
                    created_by_user_id=admin_user.id
                )
                
                db.add(lead_source)
                created_count += 1
                print(f"   ✅ Created: {source_data['name']}")
        
        db.commit()
        print(f"\n🎉 Successfully created {created_count} lead sources!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating lead sources: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_default_lead_sources()
