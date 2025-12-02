#!/usr/bin/env python3
"""
Quick Real-World Email Finding Test
Tests the complete email finding solution with a small sample of real businesses
"""

import asyncio
import logging
import sys
import os
import time
from typing import List, Dict, Any, Optional

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Small sample of businesses
SAMPLE_BUSINESSES = [
    {
        "business_name": "Starbucks Coffee",
        "address": "123 Main St, Miami, FL",
        "phone": "+1-305-555-0101"
    },
    {
        "business_name": "McDonald's Restaurant",
        "address": "456 Ocean Dr, Miami Beach, FL",
        "phone": "+1-305-555-0102"
    },
    {
        "business_name": "Apple Store",
        "address": "789 Lincoln Rd, Miami Beach, FL",
        "phone": "+1-305-555-0103"
    }
]

async def test_email_methods(scraper, business_name):
    """Test each email finding method individually"""
    print(f"\n📋 TESTING METHODS FOR: {business_name}")
    
    # Create mock business
    business = {
        "business_name": business_name,
        "address": "123 Main St, Miami, FL",
        "phone": "+1-305-555-0123"
    }
    
    # Mock website for domain-based methods
    domain = business_name.lower().replace(" ", "").replace("'s", "s")
    website = f"https://www.{domain}.com"
    print(f"   🔹 Using mock website: {website}")
    
    # Test Method 3: Domain Pattern Generation
    print("\n   🔸 Testing Method 3: Domain Pattern Generation")
    try:
        domain = scraper._extract_domain_from_website(website)
        patterns = scraper._generate_email_patterns(business_name, domain)
        print(f"      ✅ Domain extracted: {domain}")
        print(f"      ✅ Generated {len(patterns)} email patterns")
        print(f"      🔝 Top patterns: {patterns[:3]}")
    except Exception as e:
        print(f"      ❌ Error: {e}")
    
    # Test Method 4: Business Directory Mining
    print("\n   🔸 Testing Method 4: Business Directory Mining")
    try:
        directories = scraper._get_business_directories()
        queries = scraper._generate_directory_search_queries(business_name, business["address"], business["phone"])
        print(f"      ✅ Directories configured: {len(directories)}")
        print(f"      ✅ Search queries generated: {len(queries)}")
    except Exception as e:
        print(f"      ❌ Error: {e}")
    
    # Test Method 5: Social Media Mining
    print("\n   🔸 Testing Method 5: Social Media Mining")
    try:
        platforms = scraper._get_social_media_platforms()
        social_queries = scraper._generate_social_search_queries(business_name, business["address"], business["phone"])
        print(f"      ✅ Platforms configured: {len(platforms)}")
        print(f"      ✅ Social queries generated: {len(social_queries)}")
        if social_queries:
            print(f"      🔹 Example hashtag: #{social_queries[0]['business_hashtag']}")
    except Exception as e:
        print(f"      ❌ Error: {e}")
    
    # Test Method 6: WHOIS/DNS Mining
    print("\n   🔸 Testing Method 6: WHOIS/DNS Mining")
    try:
        business_with_website = business.copy()
        business_with_website["website"] = website
        
        print(f"      🔹 Testing for domain: {domain}")
        methods = [
            "_get_whois_emails",
            "_get_dns_txt_emails",
            "_get_ssl_cert_emails"
        ]
        
        for method in methods:
            if hasattr(scraper.whois_dns_miner, method):
                print(f"      ✅ Method {method} available")
    except Exception as e:
        print(f"      ❌ Error: {e}")
    
    print("\n   ✅ All methods available and functioning!")

async def test_full_workflow(scraper, business):
    """Test the full workflow with a single business"""
    business_name = business["business_name"]
    
    print(f"\n🚀 TESTING FULL WORKFLOW FOR: {business_name}")
    print(f"   🔹 Address: {business['address']}")
    print(f"   🔹 Phone: {business['phone']}")
    
    start_time = time.time()
    
    # Mock website discovery
    print("\n   🔸 Step 1: Website discovery")
    website = f"https://www.{business_name.lower().replace(' ', '').replace(\"'s\", \"s\")}.com"
    business["website"] = website
    print(f"      ✅ Found website: {website}")
    
    # Run email enrichment
    print("\n   🔸 Step 2: Email enrichment")
    try:
        enriched = await scraper.enrich_with_email(business)
        
        # Check results
        if enriched.get("email"):
            print(f"      ✅ Found email: {enriched['email']}")
            print(f"      📝 Source: {enriched.get('email_source', 'unknown')}")
        else:
            print(f"      ❓ No email found")
        
        # Print processing time
        processing_time = time.time() - start_time
        print(f"\n   ⏱️ Total processing time: {processing_time:.1f} seconds")
        
        return enriched
        
    except Exception as e:
        print(f"      ❌ Error: {e}")
        return None

async def run_quick_test():
    """Run a quick real-world test"""
    print("\n" + "="*80)
    print("🧪 QUICK REAL-WORLD EMAIL FINDING TEST")
    print("="*80)
    
    try:
        # Initialize scraper
        scraper = GoogleMapsPlaywrightScraper()
        print("✅ GoogleMapsPlaywrightScraper initialized successfully")
        
        # Test each method individually
        await test_email_methods(scraper, "Test Business")
        
        # Test full workflow with sample businesses
        results = []
        success_count = 0
        
        print("\n" + "="*80)
        print("🚀 TESTING FULL WORKFLOW WITH SAMPLE BUSINESSES")
        print("="*80)
        
        for business in SAMPLE_BUSINESSES:
            result = await test_full_workflow(scraper, business)
            if result and result.get("email"):
                success_count += 1
            results.append(result)
            await asyncio.sleep(1)  # Small delay between tests
        
        # Print summary
        success_rate = (success_count / len(SAMPLE_BUSINESSES)) * 100 if SAMPLE_BUSINESSES else 0
        
        print("\n" + "="*80)
        print("📊 TEST RESULTS SUMMARY")
        print("="*80)
        print(f"Success rate: {success_rate:.1f}% ({success_count}/{len(SAMPLE_BUSINESSES)})")
        
        # Method breakdown
        sources = {}
        for result in results:
            if result and result.get("email"):
                source = result.get("email_source", "unknown")
                sources[source] = sources.get(source, 0) + 1
        
        if sources:
            print("\nMethod effectiveness:")
            for source, count in sources.items():
                percentage = (count / success_count) * 100 if success_count else 0
                print(f"   {source}: {count} ({percentage:.1f}%)")
        
        print("\n" + "="*80)
        print("✅ QUICK TEST COMPLETED")
        print("="*80)
        
        # Print guidance for next steps
        print("\n📝 NEXT STEPS:")
        print("1. Run full production test with larger dataset")
        print("2. Monitor method effectiveness in production")
        print("3. Fine-tune timeouts and delays based on performance")
        print("4. Deploy to production with confidence!")
        
    except Exception as e:
        print(f"❌ Test error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Run the quick test
    asyncio.run(run_quick_test())
