"""
Focused test: Trace email enrichment step-by-step
Tests ONE business with a known website to see exactly where email enrichment fails
"""

import asyncio
import sys
import os
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set up detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper

async def test_single_business_enrichment():
    """Test email enrichment on a single business with website"""
    
    print("\n" + "=" * 80)
    print("  FOCUSED TEST: Email Enrichment for ONE Business")
    print("=" * 80 + "\n")
    
    try:
        scraper = GoogleMapsPlaywrightScraper()
        
        # Create a test business dict (simulating scraped data)
        test_business = {
            'business_name': 'Test Hotel with Website',
            'name': 'Test Hotel with Website',
            'website': 'https://www.tablebayhotel.co.za',  # Known hotel website
            'phone': '021 406 5000',
            'address': 'V&A Waterfront, Cape Town',
        }
        
        print(f"📊 BEFORE ENRICHMENT:")
        print(f"   Name: {test_business['business_name']}")
        print(f"   Website: {test_business['website']}")
        print(f"   Phone: {test_business['phone']}")
        print(f"   Email: {test_business.get('email', 'NONE')}")
        
        print(f"\n🔍 Starting email enrichment...\n")
        print("=" * 80)
        
        # Start browser for enrichment
        await scraper.start_browser()
        
        # Enrich with email
        enriched_business = await scraper.enrich_with_email(test_business)
        
        await scraper.close_browser()
        
        print("=" * 80)
        print(f"\n📊 AFTER ENRICHMENT:")
        print(f"   Name: {enriched_business['business_name']}")
        print(f"   Website: {enriched_business['website']}")
        print(f"   Phone: {enriched_business['phone']}")
        print(f"   Email: {enriched_business.get('email', 'NONE')}")
        print(f"   Email Source: {enriched_business.get('email_source', 'N/A')}")
        
        print(f"\n" + "=" * 80)
        print("  ANALYSIS")
        print("=" * 80)
        
        if enriched_business.get('email'):
            print(f"\n  ✅ SUCCESS: Email found and attached!")
            print(f"     Email: {enriched_business['email']}")
            print(f"     Source: {enriched_business.get('email_source')}")
        else:
            print(f"\n  ❌ FAILURE: No email attached")
            print(f"     Possible reasons:")
            print(f"     1. Website doesn't have visible email")
            print(f"     2. Email extraction regex failed")
            print(f"     3. Email validation failed")
            print(f"     4. Return value issue")
        
        print(f"\n  📝 Check the debug logs above for:")
        print(f"     - '🔍 Method 1: Scraping website'")
        print(f"     - '✅ Found email via httpx'")
        print(f"     - Email validation messages")
        print(f"\n" + "=" * 80 + "\n")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_single_business_enrichment())
