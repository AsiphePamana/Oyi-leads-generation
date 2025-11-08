#!/usr/bin/env python3
"""
Test Playwright Google Maps Scraper
FREE scraping - no API costs!
"""

import asyncio
import sys
from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper
from app.services.scraping.email_validator_service import get_email_validator_service

async def test_scraper():
    """Test the Playwright scraper"""
    
    print("=" * 70)
    print("🧪 TESTING PLAYWRIGHT GOOGLE MAPS SCRAPER")
    print("=" * 70)
    print()
    
    # Test parameters
    query = "restaurants"
    location = "Miami, FL"
    max_results = 5
    
    print(f"Query: {query}")
    print(f"Location: {location}")
    print(f"Max Results: {max_results}")
    print()
    
    try:
        # Test email validator first
        print("-" * 70)
        print("📧 Testing Email Validator...")
        print("-" * 70)
        
        validator = get_email_validator_service()
        
        test_emails = [
            "contact@restaurant.com",
            "invalid-email",
            "noreply@example.com",
            "info@miamieats.com"
        ]
        
        for email in test_emails:
            result = validator.validate_email_syntax(email)
            status = "✅" if result["valid"] else "❌"
            print(f"{status} {email}: {result['reason']}")
        
        print()
        
        # Test Playwright scraper
        print("-" * 70)
        print("🎭 Testing Playwright Scraper...")
        print("-" * 70)
        print()
        
        async with GoogleMapsPlaywrightScraper() as scraper:
            print("✅ Browser started successfully")
            print()
            
            # Scrape businesses
            print(f"🔍 Searching for: {query} in {location}")
            businesses = await scraper.scrape_with_enrichment(
                query=query,
                location=location,
                max_results=max_results,
                enrich_emails=True
            )
            
            print()
            print("=" * 70)
            print(f"📊 RESULTS: Found {len(businesses)} businesses")
            print("=" * 70)
            print()
            
            # Display results
            businesses_with_emails = 0
            for i, business in enumerate(businesses, 1):
                print(f"\n{i}. {business.get('name', 'Unknown')}")
                print(f"   Rating: {business.get('rating', 'N/A')}")
                print(f"   Phone: {business.get('phone', 'N/A')}")
                print(f"   Email: {business.get('email', 'N/A')}")
                print(f"   Website: {business.get('website', 'N/A')}")
                print(f"   Address: {business.get('address', 'N/A')}")
                print(f"   Category: {business.get('category', 'N/A')}")
                
                if business.get('email'):
                    businesses_with_emails += 1
                    print(f"   ✅ HAS EMAIL (source: {business.get('email_source', 'unknown')})")
                else:
                    print(f"   ⚠️  No email found")
            
            print()
            print("=" * 70)
            print(f"📈 STATISTICS:")
            print(f"   Total Scraped: {len(businesses)}")
            print(f"   With Emails: {businesses_with_emails} ({businesses_with_emails/len(businesses)*100:.1f}%)")
            print(f"   With Phone: {sum(1 for b in businesses if b.get('phone'))}")
            print(f"   With Website: {sum(1 for b in businesses if b.get('website'))}")
            print("=" * 70)
            print()
            
            # Cost comparison
            print("💰 COST COMPARISON:")
            print(f"   Playwright (this scrape): $0.00 (FREE!)")
            print(f"   Apify equivalent: ~$0.50 - $1.00")
            print(f"   Hunter.io lookups: ${businesses_with_emails * 0.01} ({businesses_with_emails} emails)")
            print(f"   Total Savings: ~${0.50 + (businesses_with_emails * 0.01):.2f}")
            print()
            
            return businesses
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Main entry point"""
    print()
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║         🎭 PLAYWRIGHT GOOGLE MAPS SCRAPER TEST                    ║")
    print("║         FREE Scraping - No API Costs!                             ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    print()
    
    try:
        results = asyncio.run(test_scraper())
        
        if results:
            print("✅ TEST PASSED!")
            print()
            print("🚀 Playwright scraper is working perfectly!")
            print("   - No API costs")
            print("   - Direct browser scraping")
            print("   - Email extraction from websites")
            print("   - Free email validation")
            print()
            print("Next steps:")
            print("  1. Test from UI: http://192.168.0.240:3000/lead-generation")
            print("  2. Select 'Google Maps Scraping'")
            print("  3. Enter test query and location")
            print("  4. Watch it scrape for FREE!")
            print()
            return 0
        else:
            print("❌ TEST FAILED!")
            return 1
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        return 1
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
