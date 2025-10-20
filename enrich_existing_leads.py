#!/usr/bin/env python3
"""
Script to enrich existing leads with real emails from Hunter.io

This script:
1. Finds all leads with placeholder emails (noemail+*@placeholder.com)
2. Extracts domain from their website
3. Calls Hunter.io API to find real emails
4. Updates leads with real emails
"""

import os
import sys
import re
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.models.lead import Lead
from app.services.enrichment_service import LeadEnrichmentService

# Load environment variables
load_dotenv()

# Database connection
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://oyi_leads_user:OyiLeads2025!Secure@localhost/oyi_leads_db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def extract_domain_from_website(website: str) -> str:
    """Extract domain from website URL"""
    if not website:
        return None
    
    # Remove protocol
    domain = re.sub(r'https?://(www\.)?', '', website)
    # Remove path
    domain = domain.split('/')[0]
    # Remove port
    domain = domain.split(':')[0]
    
    return domain if domain else None

def enrich_leads():
    """Enrich all leads with placeholder emails"""
    db = SessionLocal()
    enrichment_service = LeadEnrichmentService()
    
    try:
        # Find all leads with placeholder emails
        leads = db.query(Lead).filter(
            Lead.email.like('noemail+%@placeholder.com')
        ).all()
        
        print(f"Found {len(leads)} leads with placeholder emails")
        print("-" * 80)
        
        updated_count = 0
        failed_count = 0
        
        for lead in leads:
            print(f"\nProcessing: {lead.company}")
            print(f"  Current email: {lead.email}")
            print(f"  Website: {lead.website}")
            
            if not lead.website:
                print(f"  ❌ No website - skipping")
                failed_count += 1
                continue
            
            # Extract domain
            domain = extract_domain_from_website(lead.website)
            if not domain:
                print(f"  ❌ Could not extract domain - skipping")
                failed_count += 1
                continue
            
            print(f"  Domain: {domain}")
            
            # Try to find email using Hunter.io
            try:
                emails = enrichment_service.hunter.domain_search(domain, limit=1)
                
                if emails and len(emails) > 0:
                    email_data = emails[0]
                    new_email = email_data.get('email')
                    confidence = email_data.get('confidence', 0)
                    
                    if new_email:
                        # Update lead
                        lead.email = new_email
                        
                        # Update additional fields if available
                        if email_data.get('first_name'):
                            lead.first_name = email_data['first_name']
                        if email_data.get('last_name'):
                            lead.last_name = email_data['last_name']
                        if email_data.get('position'):
                            lead.job_title = email_data['position']
                        
                        # Update lead score (add 20 points for having real email)
                        lead.lead_score = (lead.lead_score or 0) + 20
                        
                        print(f"  ✅ Found email: {new_email} (confidence: {confidence}%)")
                        updated_count += 1
                    else:
                        print(f"  ⚠️  No email found")
                        failed_count += 1
                else:
                    print(f"  ⚠️  No emails found for domain")
                    failed_count += 1
                    
            except Exception as e:
                print(f"  ❌ Error: {str(e)}")
                failed_count += 1
                continue
        
        # Commit all changes
        db.commit()
        
        print("\n" + "=" * 80)
        print(f"✅ Enrichment complete!")
        print(f"   Updated: {updated_count} leads")
        print(f"   Failed: {failed_count} leads")
        print(f"   Total processed: {len(leads)} leads")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error during enrichment: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("=" * 80)
    print("LEAD EMAIL ENRICHMENT SCRIPT")
    print("=" * 80)
    print(f"Hunter.io API Key: {'✅ Configured' if os.getenv('HUNTER_IO_API_KEY') else '❌ Not configured'}")
    print()
    
    if not os.getenv('HUNTER_IO_API_KEY'):
        print("❌ ERROR: HUNTER_IO_API_KEY not found in environment variables")
        print("Please add it to your .env file")
        sys.exit(1)
    
    response = input("This will update all leads with placeholder emails. Continue? (y/n): ")
    if response.lower() != 'y':
        print("Cancelled.")
        sys.exit(0)
    
    print("\nStarting enrichment...\n")
    enrich_leads()
