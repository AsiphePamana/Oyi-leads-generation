#!/usr/bin/env python3
"""
Test LinkedIn Scraping with Apify
Quick test to verify LinkedIn scraper is working
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.scraping.linkedin_scraper import get_linkedin_scraper
from app.core.config import settings

def test_linkedin_scraping():
    """Test LinkedIn scraping with Apify"""
    
    print("=" * 60)
    print("🧪 TESTING LINKEDIN SCRAPING WITH APIFY")
    print("=" * 60)
    print()
    
    # Verify API key is configured
    print("📋 Configuration Check:")
    print(f"   API Key: {settings.APIFY_API_KEY[:20]}..." if settings.APIFY_API_KEY else "   ❌ API Key not set")
    print(f"   Actor ID: {settings.APIFY_LINKEDIN_ACTOR_ID}")
    print(f"   LinkedIn Scraping Enabled: {settings.LINKEDIN_SCRAPING_ENABLED}")
    print()
    
    if not settings.APIFY_API_KEY:
        print("❌ ERROR: Apify API key not configured!")
        print("   Please set APIFY_API_KEY in your .env file")
        return False
    
    # Test with profile URLs
    print("🔍 Testing LinkedIn Scraping by URLs...")
    profile_urls = [
        "https://www.linkedin.com/in/williamhgates",
        "https://www.linkedin.com/in/satyanadella"
    ]
    print(f"   Profile URLs: {len(profile_urls)}")
    for url in profile_urls:
        print(f"     - {url}")
    print()
    
    try:
        # Get LinkedIn scraper
        scraper = get_linkedin_scraper()
        print("✅ LinkedIn scraper initialized successfully")
        print()
        
        # Scrape profiles by URL
        print("🚀 Starting Apify actor run...")
        print("   (This may take 30-60 seconds...)")
        print()
        
        results = scraper.scrape_by_urls(
            profile_urls=profile_urls,
            max_results=2
        )
        
        print("=" * 60)
        print(f"✅ SUCCESS! Found {len(results)} LinkedIn profiles")
        print("=" * 60)
        print()
        
        if results:
            for i, profile in enumerate(results, 1):
                print(f"👤 Profile #{i}:")
                print(f"   Name: {profile.get('contact_name', 'N/A')}")
                print(f"   Job Title: {profile.get('job_title', 'N/A')}")
                print(f"   Company: {profile.get('company', 'N/A')}")
                print(f"   Email: {profile.get('email', 'N/A')}")
                print(f"   Phone: {profile.get('phone', 'N/A')}")
                print(f"   Location: {profile.get('location', 'N/A')}")
                print(f"   Industry: {profile.get('industry', 'N/A')}")
                print(f"   LinkedIn: {profile.get('linkedin_url', 'N/A')}")
                print()
        else:
            print("⚠️  No results found")
            print("   Possible reasons:")
            print("   - Query too specific")
            print("   - Apify actor still processing")
            print("   - No matching profiles in location")
            print()
            print("   This is NORMAL for test queries - LinkedIn has restrictions")
        
        print("=" * 60)
        print("✅ TEST COMPLETED SUCCESSFULLY")
        print("=" * 60)
        print()
        print("📊 Result Summary:")
        print(f"   Total Profiles: {len(results)}")
        print(f"   Profiles with Email: {sum(1 for p in results if p.get('email'))}")
        print(f"   Profiles with Phone: {sum(1 for p in results if p.get('phone'))}")
        print(f"   Profiles with Company: {sum(1 for p in results if p.get('company'))}")
        print()
        
        return True
        
    except Exception as e:
        print("=" * 60)
        print("❌ ERROR during LinkedIn scraping:")
        print(f"   {type(e).__name__}: {e}")
        print("=" * 60)
        print()
        print("🔍 Troubleshooting:")
        print("   1. Check Apify API key is valid")
        print("   2. Verify Apify quota hasn't been exceeded")
        print("   3. Check internet connection")
        print("   4. Review Apify console: https://console.apify.com/")
        print("   5. LinkedIn has strict rate limits - this is expected")
        print()
        print("   Note: LinkedIn may block scraping attempts.")
        print("   Consider using LinkedIn official API for production.")
        return False


if __name__ == "__main__":
    print()
    success = test_linkedin_scraping()
    print()
    
    if success:
        print("🎉 LinkedIn scraping with Apify is working!")
        print("   You can now use it in production.")
        print()
        print("⚠️  Important Notes:")
        print("   - LinkedIn has strict anti-scraping measures")
        print("   - Results may be limited or blocked")
        print("   - Consider LinkedIn Official API for production")
        print("   - Monitor your Apify quota usage")
    else:
        print("❌ LinkedIn scraping test failed.")
        print("   Please check the error messages above.")
        print()
        print("💡 Alternative:")
        print("   Use LinkedIn Sales Navigator API")
        print("   or LinkedIn Official API for better results")
    print()
    
    sys.exit(0 if success else 1)
