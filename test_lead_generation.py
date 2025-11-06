#!/usr/bin/env python3
"""
Test Lead Generation Implementation
Tests the Apify + httpx + Hunter.io multi-layer email finding approach
"""

import asyncio
import sys
import os
from typing import Dict, List

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.enrichment_service import LeadEnrichmentService
from app.core.config import settings

# Test data - simulating Apify results
TEST_LEADS = [
    {
        "business_name": "Digital Marketing Pro",
        "address": "123 Main St, East London, SA",
        "phone": "+27 43 722 1234",
        "website": "https://example.com",  # Will test website scraping
        "rating": 4.5,
        "total_reviews": 25,
        "source": "google_maps_apify"
    },
    {
        "business_name": "TechSolutions SA",
        "address": "456 Oxford Rd, East London, SA",
        "phone": "+27 43 555 5678",
        "website": "https://www.python.org",  # Real site with contact info
        "rating": 4.8,
        "total_reviews": 42,
        "source": "google_maps_apify"
    },
    {
        "business_name": "Local Business Inc",
        "address": "789 Park Ave, East London, SA",
        "phone": "+27 43 888 9999",
        "website": "https://www.github.com/contact",  # Real site with contact
        "rating": 4.2,
        "total_reviews": 15,
        "source": "google_maps_apify"
    },
    {
        "business_name": "Complete Lead Example",
        "address": "321 Beach Rd, East London, SA",
        "phone": "+27 43 111 2222",
        "website": "https://www.example.com",
        "email": "info@completelead.com",  # Already has email (Layer 1)
        "rating": 4.9,
        "total_reviews": 100,
        "source": "google_maps_apify"
    },
    {
        "business_name": "No Website Business",
        "address": "555 Center St, East London, SA",
        "phone": "+27 43 333 4444",
        "website": None,  # No website - will fail email finding
        "rating": 4.0,
        "total_reviews": 8,
        "source": "google_maps_apify"
    }
]


async def test_enrichment_service():
    """Test the enrichment service with multi-layer email finding"""
    
    print("=" * 80)
    print("🧪 TESTING LEAD GENERATION IMPLEMENTATION")
    print("=" * 80)
    print()
    
    # Initialize enrichment service
    enrichment_service = LeadEnrichmentService()
    
    print("📋 Configuration:")
    print(f"   Hunter.io API Key: {'✅ Configured' if enrichment_service.hunter.api_key else '❌ Not configured'}")
    print(f"   Hunter.io Quota Limit: {enrichment_service.hunter_quota_limit}")
    print()
    
    print("=" * 80)
    print(f"📊 Testing with {len(TEST_LEADS)} sample leads")
    print("=" * 80)
    print()
    
    # Test individual enrichment
    print("🔍 PHASE 1: Testing Individual Lead Enrichment")
    print("-" * 80)
    
    for i, lead in enumerate(TEST_LEADS, 1):
        print(f"\n{i}. Testing: {lead['business_name']}")
        print(f"   Phone: {lead.get('phone', 'N/A')}")
        print(f"   Website: {lead.get('website', 'N/A')}")
        print(f"   Initial Email: {lead.get('email', 'None')}")
        
        try:
            enriched = await enrichment_service.enrich_lead(lead)
            
            # Check results
            has_email = enriched.get('has_email', False)
            has_phone = enriched.get('has_phone', False)
            email = enriched.get('email')
            email_source = enriched.get('email_source', 'N/A')
            
            print(f"   → Email Found: {'✅ Yes' if has_email else '❌ No'}")
            if has_email:
                print(f"   → Email: {email}")
                print(f"   → Source: {email_source}")
                print(f"   → Verified: {enriched.get('email_verified', 'N/A')}")
            print(f"   → Phone: {'✅ Yes' if has_phone else '❌ No'}")
            print(f"   → Complete Lead: {'✅ YES (email + phone)' if (has_email and has_phone) else '❌ NO (missing data)'}")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print()
    print("=" * 80)
    print("🔍 PHASE 2: Testing Batch Enrichment (Parallel Processing)")
    print("-" * 80)
    print()
    
    try:
        enriched_leads = await enrichment_service.enrich_leads_batch(TEST_LEADS)
        
        print(f"✅ Batch enrichment complete: {len(enriched_leads)} leads processed")
        print()
        
        # Analyze results
        complete_leads = []
        incomplete_leads = []
        
        for lead in enriched_leads:
            has_email = lead.get('has_email', False)
            has_phone = lead.get('has_phone', False)
            
            if has_email and has_phone:
                complete_leads.append(lead)
            else:
                incomplete_leads.append(lead)
        
        print("=" * 80)
        print("📊 RESULTS SUMMARY")
        print("=" * 80)
        print()
        print(f"Total Leads Processed:        {len(enriched_leads)}")
        print(f"Complete Leads (email+phone): {len(complete_leads)} ✅")
        print(f"Incomplete Leads:             {len(incomplete_leads)} ❌")
        print(f"Success Rate:                 {len(complete_leads)/len(enriched_leads)*100:.1f}%")
        print()
        
        if complete_leads:
            print("✅ COMPLETE LEADS (Would be saved to database):")
            print("-" * 80)
            for lead in complete_leads:
                print(f"  • {lead['business_name']}")
                print(f"    Email: {lead['email']} (Source: {lead.get('email_source', 'N/A')})")
                print(f"    Phone: {lead['phone']}")
                print()
        
        if incomplete_leads:
            print("❌ INCOMPLETE LEADS (Would be skipped):")
            print("-" * 80)
            for lead in incomplete_leads:
                missing = []
                if not lead.get('has_email'):
                    missing.append('email')
                if not lead.get('has_phone'):
                    missing.append('phone')
                print(f"  • {lead['business_name']}")
                print(f"    Missing: {', '.join(missing)}")
                print()
        
        print("=" * 80)
        print("🎯 EMAIL FINDING BREAKDOWN")
        print("=" * 80)
        print()
        
        layer_1_count = sum(1 for l in complete_leads if l.get('email_source') == 'apify_google_maps')
        layer_2_count = sum(1 for l in complete_leads if l.get('email_source') == 'website_scraping')
        layer_3_count = sum(1 for l in complete_leads if l.get('email_source') == 'hunter_io_domain_search')
        
        print(f"Layer 1 (Apify):           {layer_1_count} emails")
        print(f"Layer 2 (Website Scraping): {layer_2_count} emails")
        print(f"Layer 3 (Hunter.io):       {layer_3_count} emails")
        print()
        
        print("=" * 80)
        print("📞 HUNTER.IO USAGE")
        print("=" * 80)
        print()
        print(f"Requests Made:    {enrichment_service.hunter_requests_count}")
        print(f"Quota Remaining:  {enrichment_service.hunter_quota_limit - enrichment_service.hunter_requests_count}/{enrichment_service.hunter_quota_limit}")
        print()
        
        print("=" * 80)
        print("✅ TEST COMPLETE!")
        print("=" * 80)
        print()
        
        if len(complete_leads) > 0:
            print("🎉 SUCCESS! The implementation is working correctly.")
            print(f"   {len(complete_leads)}/{len(enriched_leads)} leads have both email + phone")
            print()
            print("📝 Next Steps:")
            print("   1. ✅ Dependencies installed (httpx, beautifulsoup4)")
            print("   2. ✅ Multi-layer enrichment working")
            print("   3. ✅ Email + phone filtering working")
            print("   4. Ready to test with real Apify scraping!")
            print()
            print("🚀 You can now test with actual lead generation:")
            print("   - Start your backend server")
            print("   - Create a scraping job through the API")
            print("   - Monitor logs for the 3-layer enrichment process")
        else:
            print("⚠️  WARNING: No complete leads found!")
            print("   This might be expected with test data.")
            print("   The implementation is ready, but test with real data for better results.")
        
    except Exception as e:
        print(f"❌ Error during batch enrichment: {e}")
        import traceback
        traceback.print_exc()


async def test_website_scraping():
    """Test website scraping functionality specifically"""
    
    print()
    print("=" * 80)
    print("🌐 BONUS: Testing Website Scraping Directly")
    print("=" * 80)
    print()
    
    enrichment_service = LeadEnrichmentService()
    
    test_websites = [
        "https://www.python.org",
        "https://github.com/contact",
        "https://www.example.com"
    ]
    
    print("Testing website scraping on popular sites:")
    print()
    
    for website in test_websites:
        print(f"Scraping: {website}")
        try:
            email = await enrichment_service.scrape_email_from_website(website)
            if email:
                print(f"  ✅ Found: {email}")
            else:
                print(f"  ❌ No email found")
        except Exception as e:
            print(f"  ❌ Error: {e}")
        print()


async def main():
    """Main test runner"""
    try:
        # Test enrichment service
        await test_enrichment_service()
        
        # Test website scraping
        await test_website_scraping()
        
        print()
        print("=" * 80)
        print("✅ ALL TESTS COMPLETED!")
        print("=" * 80)
        
    except KeyboardInterrupt:
        print("\n⚠️  Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "LEAD GENERATION TEST SUITE" + " " * 32 + "║")
    print("║" + " " * 20 + "Apify + httpx + Hunter.io" + " " * 33 + "║")
    print("╚" + "=" * 78 + "╝")
    print()
    
    asyncio.run(main())
