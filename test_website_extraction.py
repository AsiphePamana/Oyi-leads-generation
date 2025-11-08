"""
Test: Check if websites are being extracted from Google Maps
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper

async def test_website_extraction():
    """Test website extraction"""
    
    print("\n" + "═" * 70)
    print("  🧪 TESTING: Website Extraction")
    print("═" * 70 + "\n")
    
    try:
        scraper = GoogleMapsPlaywrightScraper()
        await scraper.start_browser()
        
        # Test with hotels (known to have websites)
        query = "hotels"
        location = "Cape Town, South Africa"
        max_results = 5
        
        print(f"📍 Testing with: {query} in {location}")
        print(f"   (Hotels usually have websites)\n")
        
        # Scrape WITHOUT email enrichment first
        businesses = await scraper.search_businesses(query, location, max_results)
        
        await scraper.close_browser()
        
        print(f"✅ Scraped {len(businesses)} businesses\n")
        print("=" * 70)
        print("  CHECKING WEBSITE EXTRACTION")
        print("=" * 70 + "\n")
        
        for i, business in enumerate(businesses, 1):
            name = business.get('business_name') or business.get('name') or 'Unknown'
            website = business.get('website')
            phone = business.get('phone')
            address = business.get('address')
            
            print(f"[{i}] {name}")
            if website:
                print(f"    ✅ Website: {website}")
            else:
                print(f"    ❌ NO WEBSITE")
            
            if phone:
                print(f"    ✅ Phone: {phone}")
            else:
                print(f"    ❌ NO PHONE")
            
            if address:
                print(f"    ✅ Address: {address[:50]}...")
            
            print()
        
        # Summary
        with_website = sum(1 for b in businesses if b.get('website'))
        with_phone = sum(1 for b in businesses if b.get('phone'))
        
        print("=" * 70)
        print("  SUMMARY")
        print("=" * 70)
        print(f"\n  Businesses with websites: {with_website}/{len(businesses)} ({with_website/len(businesses)*100:.0f}%)")
        print(f"  Businesses with phones:   {with_phone}/{len(businesses)} ({with_phone/len(businesses)*100:.0f}%)")
        
        if with_website == 0:
            print("\n  ❌ CRITICAL: Website extraction is broken!")
            print("     Without websites, email enrichment can't run!\n")
        elif with_website < len(businesses):
            print(f"\n  ⚠️  Only {with_website}/{len(businesses)} have websites")
            print("     Email enrichment will only run on those with websites\n")
        else:
            print("\n  ✅ All businesses have websites!")
            print("     Email enrichment can run on all\n")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_website_extraction())
