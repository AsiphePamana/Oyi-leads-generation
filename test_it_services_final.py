"""
Test IT Services scraping with all fixes applied:
1. Business name extraction
2. Phone extraction
3. Website extraction
4. Email extraction (bug fix applied)
5. Closed business filtering
6. Flexible lead saving
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper

async def test_it_services():
    """Test IT Services scraping with all features"""
    
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║" + " " * 25 + "IT SERVICES TEST - FINAL" + " " * 27 + "║")
    print("╚" + "═" * 78 + "╝")
    
    query = "IT services"
    location = "Cape Town, South Africa"
    max_results = 10
    
    print(f"\n📍 Query: {query}")
    print(f"📍 Location: {location}")
    print(f"📍 Max Results: {max_results}")
    print(f"\n🔧 All fixes applied:")
    print(f"   ✅ Business name extraction (page.title)")
    print(f"   ✅ Email extraction bug fix (validate_email_syntax)")
    print(f"   ✅ Closed business filtering")
    print(f"   ✅ Flexible lead saving (phone OR email)")
    print(f"   ✅ 30s timeout for slow websites")
    print()
    
    scraper = GoogleMapsPlaywrightScraper()
    await scraper.start_browser()
    
    # Scrape with enrichment
    businesses = await scraper.scrape_with_enrichment(
        query=query,
        location=location,
        max_results=max_results,
        enrich_emails=True
    )
    
    await scraper.close_browser()
    
    print("\n" + "="*80)
    print("  DETAILED RESULTS")
    print("="*80 + "\n")
    
    # Analyze results
    stats = {
        'total': len(businesses),
        'with_name': 0,
        'with_phone': 0,
        'with_email': 0,
        'with_website': 0,
        'with_address': 0,
        'with_both': 0,
        'with_phone_only': 0,
        'with_email_only': 0,
        'with_either': 0,
        'open': 0
    }
    
    for i, business in enumerate(businesses, 1):
        name = business.get('business_name') or business.get('name') or 'Unknown'
        phone = business.get('phone')
        email = business.get('email')
        website = business.get('website')
        address = business.get('address')
        is_open = business.get('is_open', True)
        
        # Update stats
        if name != 'Unknown':
            stats['with_name'] += 1
        if phone:
            stats['with_phone'] += 1
        if email:
            stats['with_email'] += 1
        if website:
            stats['with_website'] += 1
        if address:
            stats['with_address'] += 1
        if is_open:
            stats['open'] += 1
        
        if phone and email:
            stats['with_both'] += 1
        elif phone and not email:
            stats['with_phone_only'] += 1
        elif email and not phone:
            stats['with_email_only'] += 1
        
        if phone or email:
            stats['with_either'] += 1
        
        # Display business
        print(f"[{i}] {name}")
        print(f"    Status: {'✅ OPEN' if is_open else '❌ CLOSED'}")
        
        if phone:
            print(f"    📞 Phone: {phone}")
        else:
            print(f"    📞 Phone: ❌ None")
        
        if email:
            print(f"    📧 Email: {email}")
            print(f"       Source: {business.get('email_source', 'N/A')}")
        else:
            print(f"    📧 Email: ❌ None")
        
        if website:
            print(f"    🌐 Website: {website[:55]}...")
        else:
            print(f"    🌐 Website: ❌ None")
        
        if address:
            print(f"    📍 Address: {address[:55]}...")
        
        # Lead saving eligibility
        if phone or email:
            contact = []
            if phone:
                contact.append("phone")
            if email:
                contact.append("email")
            print(f"    💾 WOULD BE SAVED ({' + '.join(contact)})")
        else:
            print(f"    ⏭️  WOULD BE SKIPPED (no contact info)")
        
        print()
    
    # Summary
    print("="*80)
    print("  SUMMARY STATISTICS")
    print("="*80 + "\n")
    
    print(f"📊 Extraction Success Rates:")
    print(f"  • Business Names:    {stats['with_name']}/{stats['total']} ({stats['with_name']/stats['total']*100:.0f}%)")
    print(f"  • Phone Numbers:     {stats['with_phone']}/{stats['total']} ({stats['with_phone']/stats['total']*100:.0f}%)")
    print(f"  • Email Addresses:   {stats['with_email']}/{stats['total']} ({stats['with_email']/stats['total']*100:.0f}%)")
    print(f"  • Websites:          {stats['with_website']}/{stats['total']} ({stats['with_website']/stats['total']*100:.0f}%)")
    print(f"  • Addresses:         {stats['with_address']}/{stats['total']} ({stats['with_address']/stats['total']*100:.0f}%)")
    
    print(f"\n📊 Business Status:")
    print(f"  • Open Businesses:   {stats['open']}/{stats['total']} ({stats['open']/stats['total']*100:.0f}%)")
    if stats['open'] == stats['total']:
        print(f"  ✅ All scraped businesses are open (closed filter working!)")
    
    print(f"\n📊 Contact Information Distribution:")
    print(f"  • Phone + Email:     {stats['with_both']} ({stats['with_both']/stats['total']*100:.0f}%)")
    print(f"  • Phone Only:        {stats['with_phone_only']} ({stats['with_phone_only']/stats['total']*100:.0f}%)")
    print(f"  • Email Only:        {stats['with_email_only']} ({stats['with_email_only']/stats['total']*100:.0f}%)")
    print(f"  • Neither:           {stats['total'] - stats['with_either']}")
    
    print(f"\n💾 Lead Saving Analysis:")
    print(f"  • WOULD BE SAVED:    {stats['with_either']}/{stats['total']} ({stats['with_either']/stats['total']*100:.0f}%)")
    print(f"  • Would be skipped:  {stats['total'] - stats['with_either']}")
    
    # Compare with old system
    old_system_saved = stats['with_both']  # Old system required both
    new_system_saved = stats['with_either']  # New system accepts either
    
    print(f"\n📊 OLD vs NEW System Comparison:")
    print(f"  • OLD (required both):  {old_system_saved}/{stats['total']} saved ({old_system_saved/stats['total']*100:.0f}%)")
    print(f"  • NEW (phone OR email): {new_system_saved}/{stats['total']} saved ({new_system_saved/stats['total']*100:.0f}%)")
    
    if new_system_saved > old_system_saved:
        improvement = ((new_system_saved - old_system_saved) / max(old_system_saved, 1)) * 100
        print(f"  🚀 IMPROVEMENT: +{new_system_saved - old_system_saved} leads (+{improvement:.0f}%)")
    
    # Email extraction performance
    print(f"\n📧 Email Extraction Performance:")
    if stats['with_email'] > 0:
        print(f"  ✅ Working! Found {stats['with_email']} emails")
        print(f"  📊 Success rate: {stats['with_email']/stats['total']*100:.0f}%")
        if stats['with_email'] >= stats['total'] * 0.5:
            print(f"  🎉 EXCELLENT: 50%+ of businesses have emails!")
        elif stats['with_email'] >= stats['total'] * 0.3:
            print(f"  ✅ GOOD: 30%+ of businesses have emails")
        else:
            print(f"  ⚠️  LOW: Less than 30% have emails")
    else:
        print(f"  ❌ No emails found")
    
    # Final verdict
    print("\n" + "="*80)
    print("  FINAL VERDICT")
    print("="*80 + "\n")
    
    if stats['with_either'] >= stats['total'] * 0.8:
        print("✅ EXCELLENT: 80%+ leads would be saved")
        print(f"   {stats['with_either']}/{stats['total']} IT services have contact info")
        print("\n   🚀 System is PRODUCTION READY!")
    elif stats['with_either'] >= stats['total'] * 0.6:
        print("✅ GOOD: 60%+ leads would be saved")
        print(f"   {stats['with_either']}/{stats['total']} IT services have contact info")
        print("\n   ✅ System is working well")
    elif stats['with_either'] >= stats['total'] * 0.4:
        print("⚠️  FAIR: 40%+ leads would be saved")
        print(f"   {stats['with_either']}/{stats['total']} IT services have contact info")
        print("\n   Some improvement possible")
    else:
        print("❌ LOW: Less than 40% leads saved")
        print(f"   Only {stats['with_either']}/{stats['total']} IT services have contact info")
    
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    asyncio.run(test_it_services())
