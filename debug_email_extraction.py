"""
DEBUG EMAIL EXTRACTION: Find out why emails are not being extracted from websites
We know the websites have emails (manually verified), but scraper returns 0 emails.

This script will:
1. Fetch website HTML using httpx (same method as scraper)
2. Log the full HTML content
3. Test our regex patterns on the HTML
4. Test the email validator
5. Identify exactly where the extraction fails
"""

import asyncio
import httpx
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.scraping.email_validator_service import get_email_validator_service

def print_section(title, char="="):
    print(f"\n{char * 80}")
    print(f"  {title}")
    print(f"{char * 80}\n")

async def debug_email_extraction():
    """Debug email extraction step by step"""
    
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "EMAIL EXTRACTION DEBUG INVESTIGATION" + " " * 22 + "║")
    print("╚" + "═" * 78 + "╝")
    
    # Test websites from the scraped results
    test_websites = [
        {
            "name": "Mozambik V & A Waterfront",
            "url": "https://www.mozambik.co.za/western-cape/waterfront",
            "expected_email": "waterfront@mozambik.co.za"
        },
        {
            "name": "Mzansi Restaurant",
            "url": "http://www.mzansi45.co.za/",
            "expected_email": "mbasa@mzansi45.co.za"
        },
        {
            "name": "Utopia Cape Town",
            "url": "http://www.utopiacapetown.co.za/",
            "expected_email": "Unknown (need to check)"
        }
    ]
    
    email_validator = get_email_validator_service()
    
    for test in test_websites:
        print_section(f"TESTING: {test['name']}", "=")
        print(f"URL: {test['url']}")
        print(f"Expected Email: {test['expected_email']}")
        print()
        
        try:
            # STEP 1: Fetch HTML with httpx (same as scraper)
            print("STEP 1: Fetching HTML with httpx...")
            print("-" * 80)
            
            async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                try:
                    response = await client.get(test['url'], headers=headers)
                    print(f"✅ Response Status: {response.status_code}")
                    print(f"✅ Response Size: {len(response.text)} characters")
                    print(f"✅ Content Type: {response.headers.get('content-type', 'unknown')}")
                    
                    if response.status_code != 200:
                        print(f"❌ Non-200 status code, skipping...")
                        continue
                    
                except httpx.TimeoutException as e:
                    print(f"❌ TIMEOUT: {e}")
                    print(f"   Website took longer than 30s to respond")
                    continue
                except Exception as e:
                    print(f"❌ ERROR: {e}")
                    continue
            
            # STEP 2: Search for the expected email in raw HTML
            print("\nSTEP 2: Searching for expected email in raw HTML...")
            print("-" * 80)
            
            if test['expected_email'] in response.text:
                print(f"✅ FOUND: Expected email '{test['expected_email']}' exists in HTML!")
                
                # Find context around the email
                email_index = response.text.find(test['expected_email'])
                context_start = max(0, email_index - 100)
                context_end = min(len(response.text), email_index + 100)
                context = response.text[context_start:context_end]
                
                print(f"\n📄 Context (100 chars before and after):")
                print(f"   ...{context}...")
                
            else:
                print(f"❌ NOT FOUND: Expected email not in HTML")
                print(f"   Searching for any '@' symbols...")
                
                at_count = response.text.count('@')
                print(f"   Found {at_count} '@' symbols in HTML")
                
                if at_count > 0:
                    # Show first few occurrences
                    import re
                    at_contexts = []
                    for match in re.finditer(r'.{0,50}@.{0,50}', response.text):
                        at_contexts.append(match.group())
                        if len(at_contexts) >= 5:
                            break
                    
                    print(f"\n   First {len(at_contexts)} '@' occurrences:")
                    for i, ctx in enumerate(at_contexts, 1):
                        print(f"   [{i}] ...{ctx}...")
            
            # STEP 3: Test email validator regex patterns
            print("\nSTEP 3: Testing email validator regex patterns...")
            print("-" * 80)
            
            print("Testing patterns from email_validator_service.py:")
            
            patterns = [
                (r'mailto:([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', "mailto: pattern"),
                (r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', "standard email pattern"),
                (r'email[:\s]+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', "email: pattern"),
                (r'contact[:\s]+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', "contact: pattern"),
            ]
            
            all_found_emails = []
            
            for pattern, description in patterns:
                matches = re.findall(pattern, response.text, re.IGNORECASE)
                if matches:
                    print(f"  ✅ {description}: Found {len(matches)} matches")
                    for match in matches[:3]:  # Show first 3
                        print(f"     - {match}")
                        all_found_emails.append(match)
                else:
                    print(f"  ❌ {description}: No matches")
            
            # STEP 4: Use email validator's extract_emails_from_text
            print("\nSTEP 4: Using email_validator.extract_emails_from_text()...")
            print("-" * 80)
            
            extracted_emails = email_validator.extract_emails_from_text(response.text)
            
            if extracted_emails:
                print(f"✅ Extracted {len(extracted_emails)} valid emails:")
                for email in extracted_emails:
                    print(f"   - {email}")
            else:
                print(f"❌ No emails extracted by validator")
                print(f"\n   Let's test validation on expected email manually...")
                
                if test['expected_email'] != "Unknown (need to check)":
                    validation = email_validator.validate_email_syntax(test['expected_email'])
                    print(f"\n   Manual validation of '{test['expected_email']}':")
                    print(f"   Valid: {validation['valid']}")
                    print(f"   Reason: {validation['reason']}")
            
            # STEP 5: Test on lowercase HTML
            print("\nSTEP 5: Testing on lowercase HTML (case sensitivity check)...")
            print("-" * 80)
            
            lowercase_html = response.text.lower()
            if test['expected_email'].lower() in lowercase_html:
                print(f"✅ Found in lowercase HTML")
            else:
                print(f"❌ Not found even in lowercase HTML")
            
            # STEP 6: Check for obfuscation
            print("\nSTEP 6: Checking for email obfuscation...")
            print("-" * 80)
            
            obfuscation_patterns = [
                (r'[a-z]+\s*\[at\]\s*[a-z]+', "Email [at] domain"),
                (r'[a-z]+\s*@\s*[a-z]+\s*\.\s*[a-z]+', "Spaced emails"),
                (r'&#[0-9]+;', "HTML entities"),
                (r'%40', "URL encoded @"),
            ]
            
            for pattern, description in obfuscation_patterns:
                if re.search(pattern, response.text, re.IGNORECASE):
                    print(f"  ⚠️  Found {description}")
                    matches = re.findall(pattern, response.text, re.IGNORECASE)
                    for match in matches[:2]:
                        print(f"     Example: {match}")
            
            # STEP 7: Save HTML for manual inspection
            print("\nSTEP 7: Saving HTML for manual inspection...")
            print("-" * 80)
            
            filename = f"/tmp/debug_html_{test['name'].replace(' ', '_')}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(response.text)
            print(f"✅ Saved to: {filename}")
            print(f"   You can open this file to manually search for emails")
            
            # FINAL ANALYSIS
            print("\nFINAL ANALYSIS:")
            print("-" * 80)
            
            if extracted_emails:
                print(f"✅ SUCCESS: Email extraction working for this website")
                print(f"   Found: {', '.join(extracted_emails)}")
            else:
                print(f"❌ FAILURE: Email extraction not working")
                print(f"\n   Possible causes:")
                
                if test['expected_email'] not in response.text:
                    print(f"   1. Email not in HTML (might be loaded via JavaScript)")
                else:
                    print(f"   1. Email IS in HTML")
                
                if at_count == 0:
                    print(f"   2. No @ symbols found (might be obfuscated)")
                else:
                    print(f"   2. Found {at_count} @ symbols")
                
                if not all_found_emails:
                    print(f"   3. Regex patterns not matching")
                else:
                    print(f"   3. Regex found matches but validator rejected them")
                    print(f"      Testing validator on found emails...")
                    for email in all_found_emails[:3]:
                        val = email_validator.validate_email_syntax(email)
                        print(f"      - {email}: {val['valid']} ({val['reason']})")
            
            print("\n" + "=" * 80 + "\n")
            
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            import traceback
            traceback.print_exc()
            print("\n" + "=" * 80 + "\n")
    
    print_section("SUMMARY & RECOMMENDATIONS", "=")
    print("Based on this investigation, we will identify:")
    print("  1. Whether emails are in the HTML")
    print("  2. Whether regex patterns are matching")
    print("  3. Whether email validator is rejecting valid emails")
    print("  4. Whether emails are obfuscated/encoded")
    print("  5. Whether emails are loaded via JavaScript")
    print("\nThis will tell us EXACTLY what to fix!\n")

if __name__ == "__main__":
    asyncio.run(debug_email_extraction())
