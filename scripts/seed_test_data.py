#!/usr/bin/env python3
"""
Seed test data for Oyi Lead Generation system
Run: python scripts/seed_test_data.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.models.lead import Lead, LeadStatus, LeadPriority
from app.models.user import User
from app.models.organization import Organization
from datetime import datetime, timedelta
import random

def create_test_leads(db: Session, user_id: int, org_id: int, count: int = 20):
    """Create test leads for development"""
    
    companies = [
        "TechStart Solutions", "Digital Innovations Ltd", "CloudSync Systems",
        "DataFlow Analytics", "SmartBiz Consulting", "WebPro Designs",
        "AppDev Masters", "CyberSecure Inc", "AI Ventures", "BlockChain Labs",
        "Mobile First Co", "SaaS Solutions", "DevOps Experts", "CodeCraft Studio",
        "FinTech Pioneers", "HealthTech Plus", "EduTech Systems", "RetailPro Digital",
        "LogiTech Transport", "GreenEnergy Solutions"
    ]
    
    first_names = ["John", "Sarah", "Michael", "Emily", "David", "Jessica", "James", "Emma", 
                   "Robert", "Olivia", "William", "Sophia", "Richard", "Isabella", "Thomas"]
    
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", 
                  "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson"]
    
    job_titles = ["CEO", "CTO", "Marketing Director", "Sales Manager", "Operations Manager",
                  "Product Manager", "Business Development", "IT Director", "CFO", "VP Sales"]
    
    statuses = [LeadStatus.NEW, LeadStatus.CONTACTED, LeadStatus.QUALIFIED, 
                LeadStatus.PROPOSAL, LeadStatus.NURTURING]
    
    priorities = [LeadPriority.LOW, LeadPriority.MEDIUM, LeadPriority.HIGH, LeadPriority.URGENT]
    
    leads_created = []
    
    for i in range(count):
        company = companies[i % len(companies)]
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        
        lead = Lead(
            first_name=first_name,
            last_name=last_name,
            email=f"{first_name.lower()}.{last_name.lower()}@{company.lower().replace(' ', '')}.com",
            phone=f"+27 {random.randint(60, 89)} {random.randint(100, 999)} {random.randint(1000, 9999)}",
            company=company,
            job_title=random.choice(job_titles),
            status=random.choice(statuses),
            priority=random.choice(priorities),
            lead_score=random.randint(1, 100),
            estimated_value=random.randint(5000, 50000),
            notes=f"Test lead for {company}. Interested in digital transformation solutions.",
            organization_id=org_id,
            created_by_user_id=user_id,
            is_qualified=random.choice([True, False]),
            website=f"https://www.{company.lower().replace(' ', '')}.com",
            created_at=datetime.utcnow() - timedelta(days=random.randint(0, 30))
        )
        
        db.add(lead)
        leads_created.append(lead)
    
    db.commit()
    return leads_created

def main():
    db = SessionLocal()
    
    try:
        # Get the first user (should be admin@sics.coza)
        user = db.query(User).first()
        
        if not user:
            print("❌ No users found! Please register a user first.")
            return
        
        print(f"✅ Found user: {user.email} (ID: {user.id})")
        
        # Get or create organization
        org = db.query(Organization).first()
        if not org:
            print("📝 Creating default organization...")
            org = Organization(
                name="SICS Digital Agency",
                description="Default organization for testing",
                created_by_user_id=user.id
            )
            db.add(org)
            db.commit()
            db.refresh(org)
            print(f"✅ Created organization: {org.name} (ID: {org.id})")
        else:
            print(f"✅ Found organization: {org.name} (ID: {org.id})")
        
        # Check if leads already exist
        existing_leads = db.query(Lead).count()
        if existing_leads > 0:
            print(f"⚠️  Database already has {existing_leads} leads.")
            response = input("Do you want to add more test leads? (y/n): ")
            if response.lower() != 'y':
                print("Cancelled.")
                return
        
        # Create test leads
        print("\n🔄 Creating 20 test leads...")
        leads = create_test_leads(db, user.id, org.id, count=20)
        
        print(f"\n✅ Successfully created {len(leads)} test leads!")
        print("\n📊 Lead Summary:")
        print(f"   - Total leads: {db.query(Lead).count()}")
        print(f"   - New: {db.query(Lead).filter(Lead.status == LeadStatus.NEW).count()}")
        print(f"   - Contacted: {db.query(Lead).filter(Lead.status == LeadStatus.CONTACTED).count()}")
        print(f"   - Qualified: {db.query(Lead).filter(Lead.status == LeadStatus.QUALIFIED).count()}")
        print(f"   - Proposal: {db.query(Lead).filter(Lead.status == LeadStatus.PROPOSAL).count()}")
        
        print("\n✨ Test data seeded successfully!")
        print("🌐 You can now test the dashboard at: http://localhost:3000/dashboard")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
