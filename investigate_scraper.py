"""
STEP-BY-STEP INVESTIGATION: Website Extraction & Email Attachment Bug
Traces the entire flow to find where data is lost
"""

import asyncio
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper

def print_divider(title, char="="):
    print(f"\n{char * 80}")
    print(f"  {title}")
    print(f"{char * 80}\n")

async def investigate():
    """Run complete investigation"""
    
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "SCRAPER INVESTIGATION - DETAILED TRACE" + " " * 20 + "║")
    print("╚" + "═" * 78 + "╝")
    
    # Use a business type that definitely has websites and emails
    query = "hotels"
    location = "Cape Town, South Africa"
    max_results = 3
    
    print(f"\n📍 Test Query: {query}")
    print(f"📍 Location: {location}")
    print(f"📍 Max Results: {max_results}")
    print(f"\n(Hotels are chosen because they ALWAYS have websites and contact info)\n")
    
    try:
        scraper = GoogleMapsPlaywrightScraper()
        await scraper.start_browser()
        
        print_divider("STEP 1: SCRAPING BUSINESSES (No Enrichment)", "=")
        print("Testing basic scraping WITHOUT email enrichment...")
        print("This will show if website extraction is working.\n")
        
        # First, scrape WITHOUT enrichment to see raw data
        businesses_raw = await scraper.search_businesses(query, location, max_results)
        
        print(f"✅ Scraped {len(businesses_raw)} businesses\n")
        
        print_divider("INVESTIGATION A: Website Extraction", "-")
        
        websites_found = 0
        phones_found = 0
        
        for i, business in enumerate(businesses_raw, 1):
            name = business.get('business_name') or business.get('name') or 'Unknown'
            website = business.get('website')
            phone = business.get('phone')
            address = business.get('address')
            category = business.get('category')
            
            print(f"[{i}] {name}")
            print(f"    Category: {category or 'N/A'}")
            
            if website:
                print(f"    ✅ Website: {website}")
                websites_found += 1
            else:
                print(f"    ❌ Website: MISSING")
            
            if phone:
                print(f"    ✅ Phone: {phone}")
                phones_found += 1
            else:
                print(f"    ❌ Phone: MISSING")
            
            if address:
                print(f"    ✅ Address: {address[:60]}...")
            
            print()
        
        print("📊 WEBSITE EXTRACTION ANALYSIS:")
        print(f"  - Businesses scraped: {len(businesses_raw)}")
        print(f"  - Have websites: {websites_found}/{len(businesses_raw)} ({websites_found/len(businesses_raw)*100:.0f}%)")
        print(f"  - Have phones: {phones_found}/{len(businesses_raw)} ({phones_found/len(businesses_raw)*100:.0f}%)")
        
        if websites_found == 0:
            print("\n  ❌ CRITICAL BUG: Website extraction is COMPLETELY broken!")
            print("     No websites found at all - CSS selector is wrong\n")
        elif websites_found < len(businesses_raw):
            print(f"\n  ⚠️  Website extraction partially working ({websites_found}/{len(businesses_raw)})")
            print("     Some businesses missing websites\n")
        else:
            print("\n  ✅ Website extraction working perfectly!\n")
        
        # If no websites found, skip email enrichment test
        if websites_found == 0:
            print("⚠️  Skipping email enrichment test - no websites to enrich from")
            await scraper.close_browser()
            return
        
        print_divider("STEP 2: EMAIL ENRICHMENT TEST", "=")
        print("Now testing WITH email enrichment...")
        print("This will trace where emails are lost.\n")
        
        # Now scrape WITH enrichment
        businesses_enriched = await scraper.scrape_with_enrichment(
            query=query,
            location=location,
            max_results=max_results,
            enrich_emails=True
        )
        
        print(f"\n✅ Enrichment complete: {len(businesses_enriched)} businesses returned\n")
        
        print_divider("INVESTIGATION B: Email Attachment", "-")
        
        emails_found = 0
        
        for i, business in enumerate(businesses_enriched, 1):
            name = business.get('business_name') or business.get('name') or 'Unknown'
            email = business.get('email')
            email_source = business.get('email_source')
            phone = business.get('phone')
            website = business.get('website')
            
            print(f"[{i}] {name}")
            
            if website:
                print(f"    Website: {website}")
            else:
                print(f"    Website: MISSING")
            
            if email:
                print(f"    ✅ Email: {email}")
                print(f"       Source: {email_source}")
                emails_found += 1
            else:
                print(f"    ❌ Email: MISSING")
            
            if phone:
                print(f"    Phone: {phone}")
            
            print(f"    Has both email+phone: {'✅ YES' if (email and phone) else '❌ NO'}")
            print()
        
        print("📊 EMAIL ENRICHMENT ANALYSIS:")
        print(f"  - Businesses enriched: {len(businesses_enriched)}")
        print(f"  - Have emails: {emails_found}/{len(businesses_enriched)} ({emails_found/len(businesses_enriched)*100:.0f}%)")
        print(f"  - Have both email+phone: {sum(1 for b in businesses_enriched if b.get('email') and b.get('phone'))}")
        
        if emails_found == 0:
            print("\n  ❌ CRITICAL BUG: Email attachment is COMPLETELY broken!")
            print("     Emails may be found during enrichment but not returned\n")
        elif emails_found < websites_found:
            print(f"\n  ⚠️  Email enrichment partially working ({emails_found}/{websites_found})")
            print("     Some emails may be lost during enrichment\n")
        else:
            print("\n  ✅ Email enrichment working well!\n")
        
        print_divider("INVESTIGATION C: Data Comparison", "-")
        print("Comparing BEFORE and AFTER enrichment...\n")
        
        for i in range(min(len(businesses_raw), len(businesses_enriched))):
            name_raw = businesses_raw[i].get('business_name') or businesses_raw[i].get('name')
            name_enriched = businesses_enriched[i].get('business_name') or businesses_enriched[i].get('name')
            
            print(f"[{i+1}] {name_raw}")
            
            # Compare websites
            website_before = businesses_raw[i].get('website')
            website_after = businesses_enriched[i].get('website')
            
            if website_before != website_after:
                print(f"    ⚠️  Website changed!")
                print(f"       Before: {website_before}")
                print(f"       After:  {website_after}")
            
            # Check email addition
            email_after = businesses_enriched[i].get('email')
            
            if email_after:
                print(f"    ✅ Email added: {email_after}")
            else:
                if website_before:
                    print(f"    ❌ Email NOT added (had website: {website_before})")
                else:
                    print(f"    ℹ️  Email NOT added (no website to scrape)")
            
            print()
        
        await scraper.close_browser()
        
        print_divider("FINAL DIAGNOSIS", "=")
        
        print("🔍 WEBSITE EXTRACTION:")
        if websites_found == 0:
            print("  ❌ BROKEN - Need to fix website CSS selector")
        elif websites_found == len(businesses_raw):
            print("  ✅ WORKING - All businesses have websites")
        else:
            print(f"  ⚠️  PARTIAL - {websites_found}/{len(businesses_raw)} have websites")
        
        print("\n🔍 EMAIL ENRICHMENT:")
        if emails_found == 0:
            print("  ❌ BROKEN - Emails not being attached to business objects")
        elif emails_found >= websites_found * 0.5:  # At least 50% success
            print(f"  ✅ WORKING - {emails_found}/{websites_found} websites yielded emails")
        else:
            print(f"  ⚠️  PARTIAL - Only {emails_found}/{websites_found} websites yielded emails")
        
        print("\n" + "═" * 80)
        print("  🎯 NEXT STEPS:")
        print("═" * 80)
        
        if websites_found == 0:
            print("\n  1. FIX WEBSITE EXTRACTION FIRST")
            print("     - Debug website CSS selector in _extract_business_details")
            print("     - Check Google Maps DOM for website link")
            print("     - Without websites, email enrichment can't work\n")
        
        if emails_found == 0 and websites_found > 0:
            print("\n  2. FIX EMAIL ATTACHMENT BUG")
            print("     - Check enrich_with_email return value")
            print("     - Check scrape_with_enrichment loop")
            print("     - Trace where business dict is modified\n")
        
        if emails_found > 0:
            print("\n  ✅ GOOD NEWS: Email enrichment is working!")
            print(f"     {emails_found}/{websites_found} businesses got emails")
            print("     Focus on improving success rate\n")
        
        print("=" * 80 + "\n")
        
    except Exception as e:
        print(f"\n❌ Investigation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(investigate())
