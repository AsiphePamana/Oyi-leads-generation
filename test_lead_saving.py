"""
COMPREHENSIVE TEST: Verify leads are being scraped and saved correctly
Tests the entire flow: Scraping → Enrichment → Database → Frontend
"""

import asyncio
import sys
import os
from sqlalchemy.orm import Session

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal, get_db
from app.models.lead import Lead
from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper

def print_section(title):
    """Print formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")

async def test_scraping():
    """Test the scraping process"""
    print_section("🧪 STEP 1: Testing Playwright Scraper")
    
    try:
        scraper = GoogleMapsPlaywrightScraper()
        await scraper.start_browser()
        
        print("✅ Playwright browser started")
        
        # Test with small batch
        query = "bnb"
        location = "East London, South Africa"
        max_results = 3  # Small batch for testing
        
        print(f"📍 Scraping: {query} in {location} (max {max_results} results)")
        
        businesses = await scraper.scrape_with_enrichment(
            query=query,
            location=location,
            max_results=max_results,
            enrich_emails=True
        )
        
        await scraper.close_browser()
        
        print(f"\n✅ Scraping complete: {len(businesses)} businesses found")
        
        # Show scraped data
        print_section("📊 STEP 2: Scraped Data Verification")
        
        for i, business in enumerate(businesses, 1):
            print(f"\n[{i}] Business:")
            print(f"  Name: {business.get('business_name') or business.get('name')}")
            print(f"  Email: {business.get('email') or 'NO EMAIL'}")
            print(f"  Phone: {business.get('phone') or 'NO PHONE'}")
            print(f"  Website: {business.get('website') or 'NO WEBSITE'}")
            print(f"  Address: {business.get('address') or 'NO ADDRESS'}")
            print(f"  Category: {business.get('category') or 'NO CATEGORY'}")
        
        # Count emails
        with_email = sum(1 for b in businesses if b.get('email'))
        with_phone = sum(1 for b in businesses if b.get('phone'))
        
        print(f"\n📊 Summary:")
        print(f"  Total businesses: {len(businesses)}")
        print(f"  With email: {with_email}")
        print(f"  With phone: {with_phone}")
        print(f"  With both: {sum(1 for b in businesses if b.get('email') and b.get('phone'))}")
        
        return businesses
        
    except Exception as e:
        print(f"❌ Scraping failed: {e}")
        import traceback
        traceback.print_exc()
        return []

def test_database():
    """Test database connection and check existing leads"""
    print_section("💾 STEP 3: Database Verification")
    
    try:
        db = SessionLocal()
        
        # Count total leads
        total_leads = db.query(Lead).count()
        print(f"✅ Database connected")
        print(f"📊 Total leads in database: {total_leads}")
        
        # Get recent leads (last 10)
        recent_leads = db.query(Lead).order_by(Lead.created_at.desc()).limit(10).all()
        
        print(f"\n📋 Recent leads (last 10):")
        for i, lead in enumerate(recent_leads, 1):
            print(f"\n[{i}] Lead #{lead.id}:")
            print(f"  Name: {lead.first_name} {lead.last_name}")
            print(f"  Company: {lead.company}")
            print(f"  Email: {lead.email or 'NO EMAIL'}")
            print(f"  Phone: {lead.phone or 'NO PHONE'}")
            print(f"  Created: {lead.created_at}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Database check failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def simulate_lead_saving(businesses):
    """Simulate the lead saving process from the Celery task"""
    print_section("💾 STEP 4: Simulating Lead Saving Process")
    
    if not businesses:
        print("⚠️  No businesses to save (scraping returned empty list)")
        return
    
    print("📝 Simulating what the Celery task would do...\n")
    
    saved_count = 0
    skipped_count = 0
    
    for i, business in enumerate(businesses, 1):
        business_name = business.get('business_name') or business.get('name') or 'Unknown'
        email = business.get('email')
        phone = business.get('phone')
        
        print(f"[{i}] Processing: {business_name}")
        
        # Check if would be saved (needs both email and phone)
        if email and phone:
            print(f"  ✅ Would SAVE: Has email ({email}) and phone ({phone})")
            saved_count += 1
        elif email and not phone:
            print(f"  ⚠️  Would SKIP: Has email ({email}) but missing phone")
            skipped_count += 1
        elif phone and not email:
            print(f"  ⚠️  Would SKIP: Has phone ({phone}) but missing email")
            skipped_count += 1
        else:
            print(f"  ❌ Would SKIP: Missing both email and phone")
            skipped_count += 1
    
    print(f"\n📊 Simulation Summary:")
    print(f"  Would save: {saved_count} leads")
    print(f"  Would skip: {skipped_count} leads")
    print(f"  Save rate: {saved_count}/{len(businesses)} ({saved_count/len(businesses)*100:.1f}%)")

def check_frontend_ready():
    """Check if leads are ready for frontend display"""
    print_section("🎨 STEP 5: Frontend Display Check")
    
    try:
        db = SessionLocal()
        
        # Get leads that would be shown on frontend
        leads = db.query(Lead).order_by(Lead.created_at.desc()).limit(5).all()
        
        if not leads:
            print("⚠️  No leads found in database")
            db.close()
            return
        
        print("✅ Sample leads as they would appear on frontend:\n")
        print("─" * 70)
        print(f"{'NAME':<25} {'EMAIL':<25} {'COMPANY':<20}")
        print("─" * 70)
        
        for lead in leads:
            name = f"{lead.first_name} {lead.last_name}".strip() or '-'
            email = lead.email or '-'
            company = lead.company or '-'
            
            # Truncate long values
            name = name[:24]
            email = email[:24]
            company = company[:19]
            
            print(f"{name:<25} {email:<25} {company:<20}")
            
            # Show category below name (like frontend)
            if lead.job_title:
                print(f"  {lead.job_title}")
        
        print("─" * 70)
        
        db.close()
        
    except Exception as e:
        print(f"❌ Frontend check failed: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """Run all tests"""
    print("\n" + "╔" + "═" * 68 + "╗")
    print("║" + " " * 15 + "COMPREHENSIVE LEAD SAVING TEST" + " " * 23 + "║")
    print("╚" + "═" * 68 + "╝")
    
    # Step 1: Test scraping
    businesses = await test_scraping()
    
    # Step 2: Check database
    db_ok = test_database()
    
    # Step 3: Simulate saving
    if businesses:
        simulate_lead_saving(businesses)
    
    # Step 4: Check frontend display
    if db_ok:
        check_frontend_ready()
    
    # Final summary
    print_section("🎯 FINAL SUMMARY")
    
    if businesses:
        with_email = sum(1 for b in businesses if b.get('email'))
        with_phone = sum(1 for b in businesses if b.get('phone'))
        with_both = sum(1 for b in businesses if b.get('email') and b.get('phone'))
        
        print("✅ Scraping: WORKING")
        print(f"  - Found {len(businesses)} businesses")
        print(f"  - {with_email} have emails")
        print(f"  - {with_phone} have phone numbers")
        print(f"  - {with_both} have BOTH (will be saved)")
        
        if with_both == 0:
            print("\n⚠️  WARNING: No businesses have both email AND phone!")
            print("   This is why 0 leads are being saved.")
            print("   Most B&Bs don't show phone numbers on Google Maps.")
    else:
        print("❌ Scraping: FAILED")
        print("   No businesses were scraped")
    
    if db_ok:
        print("\n✅ Database: CONNECTED")
        print("   Leads can be saved and retrieved")
    else:
        print("\n❌ Database: FAILED")
        print("   Cannot save or retrieve leads")
    
    print("\n" + "═" * 70)
    print("Test complete! Check the output above for details.")
    print("═" * 70 + "\n")

if __name__ == "__main__":
    asyncio.run(main())
