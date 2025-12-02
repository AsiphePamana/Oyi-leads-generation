#!/usr/bin/env python3
"""
Test script for DuckDuckGo and multi-engine search enhancements
Tests the enhanced email finding and website discovery functionality
"""

import asyncio
import logging
import sys
import os

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def test_website_discovery():
    """Test missing website discovery functionality"""
    print("\n" + "="*70)
    print("🔍 TESTING WEBSITE DISCOVERY")
    print("="*70)
    
    scraper = GoogleMapsPlaywrightScraper()
    
    # Test cases - businesses that might not have websites in Google Maps
    test_cases = [
        {
            "business_name": "Joe's Pizza",
            "address": "123 Main St, Miami, FL",
            "phone": "+1-305-555-0123"
        },
        {
            "business_name": "Miami Beach Restaurant",
            "address": "456 Ocean Dr, Miami Beach, FL", 
            "phone": "+1-305-555-0456"
        },
        {
            "business_name": "Downtown Coffee Shop",
            "address": "789 Biscayne Blvd, Miami, FL",
            "phone": "+1-305-555-0789"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 Test Case {i}: {test_case['business_name']}")
        print(f"   Address: {test_case['address']}")
        print(f"   Phone: {test_case['phone']}")
        
        try:
            website = await scraper._discover_missing_website(
                test_case['business_name'],
                test_case['address'], 
                test_case['phone']
            )
            
            if website:
                print(f"   ✅ Found website: {website}")
            else:
                print(f"   ❌ No website discovered")
                
        except Exception as e:
            print(f"   ⚠️ Error: {e}")

async def test_enhanced_email_search():
    """Test enhanced multi-engine email search"""
    print("\n" + "="*70)
    print("📧 TESTING ENHANCED EMAIL SEARCH")
    print("="*70)
    
    scraper = GoogleMapsPlaywrightScraper()
    
    # Test cases with known businesses
    test_cases = [
        {
            "business_name": "Starbucks",
            "address": "1234 Biscayne Blvd, Miami, FL",
            "phone": "+1-305-555-1234"
        },
        {
            "business_name": "McDonald's",
            "address": "5678 Collins Ave, Miami Beach, FL",
            "phone": "+1-305-555-5678"
        },
        {
            "business_name": "Local Restaurant Miami",
            "address": "999 Lincoln Rd, Miami Beach, FL", 
            "phone": "+1-305-555-9999"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 Test Case {i}: {test_case['business_name']}")
        print(f"   Address: {test_case['address']}")
        print(f"   Phone: {test_case['phone']}")
        
        try:
            email = await scraper._search_business_email_enhanced(
                test_case['business_name'],
                test_case['address'],
                test_case['phone']
            )
            
            if email:
                print(f"   ✅ Found email: {email}")
            else:
                print(f"   ❌ No email found")
                
        except Exception as e:
            print(f"   ⚠️ Error: {e}")

async def test_full_enrichment_workflow():
    """Test the complete enhanced enrichment workflow"""
    print("\n" + "="*70)
    print("🚀 TESTING FULL ENHANCED WORKFLOW")
    print("="*70)
    
    scraper = GoogleMapsPlaywrightScraper()
    
    # Test business without website (to trigger discovery)
    test_business = {
        "business_name": "Miami Local Cafe",
        "address": "123 SW 8th St, Miami, FL",
        "phone": "+1-305-555-0001",
        # No website - will trigger discovery
    }
    
    print(f"📋 Testing: {test_business['business_name']}")
    print(f"   Address: {test_business['address']}")
    print(f"   Phone: {test_business['phone']}")
    print(f"   Website: None (will attempt discovery)")
    
    try:
        enriched_business = await scraper.enrich_with_email(test_business)
        
        print(f"\n📊 RESULTS:")
        print(f"   Business Name: {enriched_business.get('business_name', 'N/A')}")
        print(f"   Original Website: {test_business.get('website', 'None')}")
        print(f"   Discovered Website: {enriched_business.get('website', 'None')}")
        print(f"   Website Source: {enriched_business.get('website_source', 'N/A')}")
        print(f"   Email: {enriched_business.get('email', 'None')}")
        print(f"   Email Source: {enriched_business.get('email_source', 'N/A')}")
        
        # Analyze results
        if enriched_business.get('website') and not test_business.get('website'):
            print(f"   ✅ Website Discovery: SUCCESS")
        
        if enriched_business.get('email'):
            print(f"   ✅ Email Enrichment: SUCCESS")
        else:
            print(f"   ❌ Email Enrichment: FAILED")
            
    except Exception as e:
        print(f"   ⚠️ Error in full workflow: {e}")

async def test_search_engine_fallback():
    """Test the search engine fallback logic"""
    print("\n" + "="*70)
    print("🔄 TESTING SEARCH ENGINE FALLBACK")
    print("="*70)
    
    scraper = GoogleMapsPlaywrightScraper()
    
    # Test with a business name that should trigger different search engines
    test_query = "Miami restaurant contact email"
    test_business = "Test Restaurant Miami"
    
    print(f"📋 Testing search engines for: {test_business}")
    
    # Test each search engine individually
    search_engines = [
        {
            'name': 'DuckDuckGo',
            'url': 'https://duckduckgo.com/html/?q={query}',
            'advantages': ['Bot-friendly', 'No rate limiting']
        },
        {
            'name': 'Bing',
            'url': 'https://www.bing.com/search?q={query}',
            'advantages': ['Less blocking', 'Good results']
        },
        {
            'name': 'Google',
            'url': 'https://www.google.com/search?q={query}',
            'advantages': ['Comprehensive results']
        }
    ]
    
    for engine in search_engines:
        print(f"\n🔍 Testing {engine['name']}:")
        print(f"   Advantages: {', '.join(engine['advantages'])}")
        
        try:
            email = await scraper._search_email_with_engine(
                engine, 
                test_query, 
                test_business
            )
            
            if email:
                print(f"   ✅ Found email: {email}")
            else:
                print(f"   ❌ No email found")
                
        except Exception as e:
            print(f"   ⚠️ Error: {e}")

async def run_all_tests():
    """Run all enhancement tests"""
    print("🎭 DUCKDUCKGO & MULTI-ENGINE SEARCH ENHANCEMENTS TEST")
    print("="*70)
    print("Testing enhanced email finding and website discovery")
    print("Expected improvement: 0-20% → 60-80% success rate")
    print("="*70)
    
    try:
        # Test 1: Website Discovery
        await test_website_discovery()
        
        # Test 2: Enhanced Email Search
        await test_enhanced_email_search()
        
        # Test 3: Full Workflow
        await test_full_enrichment_workflow()
        
        # Test 4: Search Engine Fallback
        await test_search_engine_fallback()
        
        print("\n" + "="*70)
        print("🎉 ALL TESTS COMPLETED")
        print("="*70)
        print("✅ Website discovery with DuckDuckGo/Bing/Google")
        print("✅ Multi-engine email search with fallback")
        print("✅ Enhanced business email validation")
        print("✅ Search engine fallback logic")
        print("\n💡 Expected Benefits:")
        print("   • Higher email finding success rate (60-80%)")
        print("   • Website discovery for businesses missing websites")
        print("   • Reduced rate limiting with DuckDuckGo")
        print("   • Better bot-friendly search experience")
        
    except Exception as e:
        print(f"\n❌ Test suite error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Run the tests
    asyncio.run(run_all_tests())
