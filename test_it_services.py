"""
Quick test: IT services scraping with detailed logging
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper

async def test_it_services():
    """Test IT services scraping"""
    
    print("\n" + "═" * 70)
    print("  🧪 TESTING: IT Services in East London, South Africa")
    print("═" * 70 + "\n")
    
    try:
        scraper = GoogleMapsPlaywrightScraper()
        await scraper.start_browser()
        
        print("✅ Browser started\n")
        
        # Scrape IT services
        query = "IT services"
        location = "East London, South Africa"
        max_results = 5
        
        print(f"📍 Query: {query}")
        print(f"📍 Location: {location}")
        print(f"📍 Max results: {max_results}\n")
        
        print("🔍 Starting scrape with email enrichment...\n")
        
        businesses = await scraper.scrape_with_enrichment(
            query=query,
            location=location,
            max_results=max_results,
            enrich_emails=True
        )
        
        await scraper.close_browser()
        
        print("\n" + "═" * 70)
        print(f"  📊 RESULTS: {len(businesses)} businesses scraped")
        print("═" * 70 + "\n")
        
        # Show detailed results
        for i, business in enumerate(businesses, 1):
            name = business.get('business_name') or business.get('name') or 'Unknown'
            email = business.get('email')
            phone = business.get('phone')
            website = business.get('website')
            category = business.get('category')
            
            print(f"\n[{i}] {name}")
            print(f"    Category: {category or 'N/A'}")
            print(f"    Email:    {email or '❌ NO EMAIL'}")
            print(f"    Phone:    {phone or '❌ NO PHONE'}")
            print(f"    Website:  {website or 'N/A'}")
            
            # Check if would be saved
            if email and phone:
                print(f"    Status:   ✅ WOULD BE SAVED (has both email + phone)")
            elif email:
                print(f"    Status:   ⚠️  Would skip (has email but no phone)")
            elif phone:
                print(f"    Status:   ⚠️  Would skip (has phone but no email)")
            else:
                print(f"    Status:   ❌ Would skip (missing both)")
        
        # Summary
        print("\n" + "═" * 70)
        print("  📊 SUMMARY")
        print("═" * 70)
        
        total = len(businesses)
        with_email = sum(1 for b in businesses if b.get('email'))
        with_phone = sum(1 for b in businesses if b.get('phone'))
        with_both = sum(1 for b in businesses if b.get('email') and b.get('phone'))
        
        print(f"\n  Total businesses:     {total}")
        print(f"  With email:           {with_email} ({with_email/total*100:.0f}%)")
        print(f"  With phone:           {with_phone} ({with_phone/total*100:.0f}%)")
        print(f"  With BOTH:            {with_both} ({with_both/total*100:.0f}%)")
        print(f"  WOULD BE SAVED:       {with_both} leads ✅\n")
        
        if with_both == 0:
            print("⚠️  WARNING: No leads would be saved!")
            print("   Businesses need BOTH email AND phone to be saved.\n")
        else:
            print(f"✅ SUCCESS: {with_both} leads would be saved to database!\n")
        
        print("═" * 70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_it_services())
