"""
Test Simulation: Guaranteed Email Leads Feature
Shows exactly what will happen when scraping with the new logic
"""

def simulate_scraping(target_leads=5, email_find_rate=0.6):
    """
    Simulate the new scraping behavior
    
    Args:
        target_leads: Number of leads WITH emails requested
        email_find_rate: Percentage of leads that have emails (0.0 to 1.0)
    """
    
    print("=" * 80)
    print(f"🎯 SIMULATION: Request {target_leads} leads WITH verified emails")
    print(f"📊 Assumed email find rate: {int(email_find_rate * 100)}%")
    print("=" * 80)
    
    leads_with_emails = 0
    total_scraped = 0
    batch_number = 1
    max_scrape_attempts = target_leads * 3
    
    # Simulate scraped businesses
    mock_businesses = [
        {"name": "East End Plumbers", "email": "info@eastendplumbers.co.uk", "phone": "+44 20 8611 2591"},
        {"name": "London Plumbers", "email": None, "phone": "+44 7735 743440"},
        {"name": "Expert Plumbers", "email": "info@expertplumbers.com", "phone": "+44 7943 144166"},
        {"name": "Emergency Plumber", "email": None, "phone": "+44 7476 635835"},
        {"name": "Aza & Sons", "email": "info@azasons.com", "phone": "+44 7955 014805"},
        {"name": "Quick Fix", "email": None, "phone": "+44 20 1234 5678"},
        {"name": "Pro Plumbing", "email": "contact@proplumbing.co.uk", "phone": "+44 20 9876 5432"},
        {"name": "Local Plumber", "email": None, "phone": "+44 7123 456789"},
        {"name": "City Plumbers", "email": "info@cityplumbers.com", "phone": "+44 20 5555 1234"},
        {"name": "Home Services", "email": "hello@homeservices.co.uk", "phone": "+44 7999 888777"},
    ]
    
    business_index = 0
    
    while leads_with_emails < target_leads and total_scraped < max_scrape_attempts:
        # Calculate batch size
        remaining = target_leads - leads_with_emails
        batch_size = min(remaining * 2, 20)
        
        print(f"\n📦 Batch {batch_number}:")
        print(f"   Need: {remaining} more leads with emails")
        print(f"   Scraping: {batch_size} businesses...")
        
        batch_scraped = []
        batch_emails_found = 0
        
        # Scrape batch
        for i in range(batch_size):
            if business_index < len(mock_businesses):
                business = mock_businesses[business_index]
                batch_scraped.append(business)
                business_index += 1
            else:
                # Generate mock business
                has_email = (i % 2 == 0) if email_find_rate >= 0.5 else (i % 3 == 0)
                business = {
                    "name": f"Business {business_index + 1}",
                    "email": f"info@business{business_index + 1}.com" if has_email else None,
                    "phone": f"+44 {business_index:010d}"
                }
                batch_scraped.append(business)
                business_index += 1
        
        total_scraped += len(batch_scraped)
        
        print(f"   ✅ Scraped: {len(batch_scraped)} businesses")
        print(f"\n   🔍 Finding emails with Hunter.io...")
        
        # Process each business
        for business in batch_scraped:
            if business["email"]:
                print(f"      ✅ {business['name']}: {business['email']}")
                batch_emails_found += 1
            else:
                print(f"      ⏭️  {business['name']}: No email - SKIPPED")
        
        leads_with_emails += batch_emails_found
        
        print(f"\n   📊 Batch {batch_number} Results:")
        print(f"      Scraped: {len(batch_scraped)} businesses")
        print(f"      Emails found: {batch_emails_found}")
        print(f"      Total leads with emails: {leads_with_emails}/{target_leads}")
        
        # Check if target reached
        if leads_with_emails >= target_leads:
            print(f"\n   🎉 TARGET REACHED! {leads_with_emails} leads with verified emails")
            break
        
        # Check max limit
        if total_scraped >= max_scrape_attempts:
            print(f"\n   ⚠️  Maximum scraping limit reached ({max_scrape_attempts})")
            print(f"      Only found {leads_with_emails}/{target_leads} leads with emails")
            break
        
        batch_number += 1
    
    print("\n" + "=" * 80)
    print("📊 FINAL RESULTS:")
    print("=" * 80)
    print(f"✅ Leads with verified emails: {leads_with_emails}")
    print(f"📦 Total businesses scraped: {total_scraped}")
    print(f"🔄 Batches processed: {batch_number}")
    print(f"📈 Actual email find rate: {int((leads_with_emails / total_scraped) * 100)}%")
    print(f"🎯 Target reached: {'YES ✅' if leads_with_emails >= target_leads else 'NO ❌'}")
    print("=" * 80)
    
    # What the user gets
    print("\n📬 WHAT YOU GET IN YOUR DATABASE:")
    print("-" * 80)
    for i in range(min(leads_with_emails, target_leads)):
        print(f"   Lead {i+1}: ✅ Has verified email, phone, website")
    print("-" * 80)
    print(f"🚀 Ready for email campaigns: {min(leads_with_emails, target_leads)} leads")
    print("=" * 80)

if __name__ == "__main__":
    print("\n\n")
    print("🧪 TEST SCENARIO 1: Request 5 leads (60% email find rate)")
    print("=" * 80)
    simulate_scraping(target_leads=5, email_find_rate=0.6)
    
    print("\n\n")
    print("🧪 TEST SCENARIO 2: Request 3 leads (50% email find rate)")
    print("=" * 80)
    simulate_scraping(target_leads=3, email_find_rate=0.5)
    
    print("\n\n")
    print("🧪 TEST SCENARIO 3: Request 10 leads (70% email find rate)")
    print("=" * 80)
    simulate_scraping(target_leads=10, email_find_rate=0.7)
