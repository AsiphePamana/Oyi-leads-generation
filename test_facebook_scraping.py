#!/usr/bin/env python3
"""
Test Facebook Scraping with Apify
Quick test to verify Facebook scraper is working
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.scrapers.facebook_scraper import facebook_scraper
from app.core.config import settings

def test_facebook_scraping():
    """Test Facebook scraping with Apify"""
    
    print("=" * 60)
    print("🧪 TESTING FACEBOOK SCRAPING WITH APIFY")
    print("=" * 60)
    print()
    
    # Verify API key is configured
    print("📋 Configuration Check:")
    print(f"   API Key: {settings.APIFY_API_KEY[:20]}..." if settings.APIFY_API_KEY else "   ❌ API Key not set")
    print(f"   Actor ID: {settings.APIFY_FACEBOOK_ACTOR_ID}")
    print(f"   Facebook Scraping Enabled: {settings.FACEBOOK_SCRAPING_ENABLED}")
    print()
    
    if not settings.APIFY_API_KEY:
        print("❌ ERROR: Apify API key not configured!")
        print("   Please set APIFY_API_KEY in your .env file")
        return False
    
    # Test search
    print("🔍 Testing Facebook Search...")
    print(f"   Query: 'restaurants'")
    print(f"   Location: 'Cape Town'")
    print(f"   Max Results: 3")
    print()
    
    try:
        # Search for restaurants in Cape Town
        results = facebook_scraper.search_business_pages(
            query="restaurants",
            location="Cape Town",
            max_results=3
        )
        
        print("=" * 60)
        print(f"✅ SUCCESS! Found {len(results)} Facebook pages")
        print("=" * 60)
        print()
        
        if results:
            for i, business in enumerate(results, 1):
                print(f"📍 Business #{i}:")
                print(f"   Name: {business.get('business_name', 'N/A')}")
                print(f"   Facebook: {business.get('facebook_url', 'N/A')}")
                print(f"   Email: {business.get('email', 'N/A')}")
                print(f"   Phone: {business.get('phone', 'N/A')}")
                print(f"   Website: {business.get('website', 'N/A')}")
                print(f"   Category: {business.get('category', 'N/A')}")
                print(f"   Address: {business.get('address', 'N/A')}")
                print(f"   Rating: {business.get('rating', 'N/A')}")
                print(f"   Likes: {business.get('likes', 'N/A')}")
                print()
        else:
            print("⚠️  No results found (this might be normal for the test query)")
            print("   Possible reasons:")
            print("   - Query too specific")
            print("   - Apify actor still processing")
            print("   - No matching pages in location")
        
        print("=" * 60)
        print("✅ TEST COMPLETED SUCCESSFULLY")
        print("=" * 60)
        return True
        
    except Exception as e:
        print("=" * 60)
        print("❌ ERROR during Facebook scraping:")
        print(f"   {type(e).__name__}: {e}")
        print("=" * 60)
        print()
        print("🔍 Troubleshooting:")
        print("   1. Check Apify API key is valid")
        print("   2. Verify Apify quota hasn't been exceeded")
        print("   3. Check internet connection")
        print("   4. Review Apify console: https://console.apify.com/")
        return False


if __name__ == "__main__":
    print()
    success = test_facebook_scraping()
    print()
    
    if success:
        print("🎉 Facebook scraping with Apify is working!")
        print("   You can now use it in production.")
    else:
        print("❌ Facebook scraping test failed.")
        print("   Please check the error messages above.")
    print()
    
    sys.exit(0 if success else 1)
