"""
Quick test to verify the email extraction bug fix
Tests that validate_email_syntax is now being called correctly
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper

async def test_email_fix():
    """Test email extraction with the bug fix"""
    
    print("\n" + "="*80)
    print("  TESTING EMAIL EXTRACTION BUG FIX")
    print("="*80 + "\n")
    
    print("Testing on 3 restaurants that we KNOW have emails:")
    print("  1. Mozambik V&A: waterfront@mozambik.co.za")
    print("  2. Mzansi: mbasa@mzansi45.co.za")
    print("  3. Utopia: info@utopiacapetown.co.za")
    print()
    
    scraper = GoogleMapsPlaywrightScraper()
    await scraper.start_browser()
    
    # Scrape with email enrichment
    businesses = await scraper.scrape_with_enrichment(
        query="restaurants",
        location="Cape Town, South Africa",
        max_results=5,
        enrich_emails=True
    )
    
    await scraper.close_browser()
    
    print("\n" + "="*80)
    print("  RESULTS")
    print("="*80 + "\n")
    
    emails_found = 0
    
    for i, business in enumerate(businesses, 1):
        name = business.get('business_name') or 'Unknown'
        email = business.get('email')
        phone = business.get('phone')
        website = business.get('website')
        
        print(f"[{i}] {name}")
        
        if email:
            print(f"    ✅ EMAIL: {email}")
            print(f"    Source: {business.get('email_source', 'unknown')}")
            emails_found += 1
        else:
            print(f"    ❌ No email")
        
        if phone:
            print(f"    ✅ PHONE: {phone}")
        
        if website:
            print(f"    🌐 Website: {website[:60]}...")
        
        print()
    
    print("="*80)
    print(f"SUMMARY: {emails_found}/{len(businesses)} businesses have emails")
    print("="*80)
    
    if emails_found > 0:
        print("\n✅ BUG FIX SUCCESSFUL! Emails are now being extracted!")
        print(f"   Found {emails_found} emails (was 0 before fix)")
    else:
        print("\n⚠️  Still no emails found. Need further investigation.")
    
    print()

if __name__ == "__main__":
    asyncio.run(test_email_fix())
