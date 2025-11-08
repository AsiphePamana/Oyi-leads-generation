"""
Debug: Inspect actual Google Maps DOM to find correct selectors
Opens Google Maps, navigates to a business, and extracts ALL possible selectors
"""

import asyncio
from playwright.async_api import async_playwright
import re

async def debug_dom():
    """Debug the actual DOM structure"""
    
    print("\n" + "=" * 80)
    print("  GOOGLE MAPS DOM INSPECTOR")
    print("=" * 80 + "\n")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Visible browser
        context = await browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = await context.new_page()
        
        # Navigate to Google Maps and search for a known business
        print("🔍 Searching for: The Table Bay Hotel, Cape Town")
        print("   (We know this hotel has website, phone, address)\n")
        
        query = "The Table Bay Hotel"
        location = "Cape Town, South Africa"
        
        search_url = f"https://www.google.com/maps/search/{query}+{location}"
        
        await page.goto(search_url)
        await asyncio.sleep(5)  # Wait for results
        
        # Click first result
        print("📍 Clicking first result...\n")
        first_result = await page.query_selector('a[href^="https://www.google.com/maps/place"]')
        if first_result:
            await first_result.click()
            await asyncio.sleep(5)  # Wait for details panel
        
        print("=" * 80)
        print("  EXTRACTING DOM ELEMENTS")
        print("=" * 80 + "\n")
        
        # 1. Get page title (we know this works)
        title = await page.title()
        print(f"✅ Page Title: {title}")
        business_name = title.replace(" - Google Maps", "").strip()
        print(f"   Business Name: {business_name}\n")
        
        # 2. Test website selectors
        print("🔍 TESTING WEBSITE SELECTORS:")
        print("-" * 80)
        
        website_selectors = [
            'a[data-item-id="authority"]',
            'a[data-tooltip="Open website"]',
            'a[aria-label*="Website"]',
            'a[href*="http"]:has-text("Website")',
            'div[data-section-id="authority"] a',
            'button[data-item-id="authority"]',
        ]
        
        for selector in website_selectors:
            try:
                element = await page.query_selector(selector)
                if element:
                    href = await element.get_attribute('href')
                    text = await element.inner_text() if await element.inner_text() else ''
                    aria_label = await element.get_attribute('aria-label')
                    
                    print(f"  ✅ FOUND: {selector}")
                    print(f"     href: {href}")
                    print(f"     text: {text}")
                    print(f"     aria-label: {aria_label}")
                else:
                    print(f"  ❌ Not found: {selector}")
            except Exception as e:
                print(f"  ❌ Error with {selector}: {e}")
        
        print()
        
        # 3. Test phone selectors
        print("🔍 TESTING PHONE SELECTORS:")
        print("-" * 80)
        
        phone_selectors = [
            'button[data-item-id^="phone"]',
            'button[data-tooltip*="phone"]',
            'button[aria-label*="Phone"]',
            'div[data-section-id*="phone"]',
            'button:has-text("Phone")',
            'a[href^="tel:"]',
        ]
        
        for selector in phone_selectors:
            try:
                element = await page.query_selector(selector)
                if element:
                    text = await element.inner_text()
                    aria_label = await element.get_attribute('aria-label')
                    data_id = await element.get_attribute('data-item-id')
                    
                    print(f"  ✅ FOUND: {selector}")
                    print(f"     text: {text}")
                    print(f"     aria-label: {aria_label}")
                    print(f"     data-item-id: {data_id}")
                else:
                    print(f"  ❌ Not found: {selector}")
            except Exception as e:
                print(f"  ❌ Error with {selector}: {e}")
        
        print()
        
        # 4. Test address selectors
        print("🔍 TESTING ADDRESS SELECTORS:")
        print("-" * 80)
        
        address_selectors = [
            'button[data-item-id="address"]',
            'button[data-tooltip*="address"]',
            'button[aria-label*="Address"]',
            'div[data-section-id="address"]',
        ]
        
        for selector in address_selectors:
            try:
                element = await page.query_selector(selector)
                if element:
                    text = await element.inner_text()
                    aria_label = await element.get_attribute('aria-label')
                    
                    print(f"  ✅ FOUND: {selector}")
                    print(f"     text: {text}")
                    print(f"     aria-label: {aria_label}")
                else:
                    print(f"  ❌ Not found: {selector}")
            except Exception as e:
                print(f"  ❌ Error with {selector}: {e}")
        
        print()
        
        # 5. Dump all buttons to see what data-item-id values exist
        print("🔍 ALL BUTTONS WITH data-item-id:")
        print("-" * 80)
        
        all_buttons = await page.query_selector_all('button[data-item-id]')
        print(f"Found {len(all_buttons)} buttons with data-item-id\n")
        
        for i, button in enumerate(all_buttons[:20], 1):  # First 20
            data_id = await button.get_attribute('data-item-id')
            try:
                text = (await button.inner_text())[:50]  # First 50 chars
            except:
                text = ''
            print(f"  [{i}] data-item-id='{data_id}' → {text}")
        
        print()
        
        # 6. Dump all links to see website links
        print("🔍 ALL LINKS (first 20):")
        print("-" * 80)
        
        all_links = await page.query_selector_all('a[href]')
        print(f"Found {len(all_links)} links\n")
        
        for i, link in enumerate(all_links[:20], 1):
            href = await link.get_attribute('href')
            data_id = await link.get_attribute('data-item-id')
            try:
                text = (await link.inner_text())[:30]
            except:
                text = ''
            
            # Only show external links or those with data-item-id
            if data_id or (href and not href.startswith('/') and 'google.com' not in href):
                print(f"  [{i}] href='{href[:60]}...'")
                if data_id:
                    print(f"      data-item-id='{data_id}'")
                if text:
                    print(f"      text='{text}'")
        
        print("\n" + "=" * 80)
        print("  WAITING 30 SECONDS - INSPECT THE PAGE MANUALLY")
        print("=" * 80)
        print("\nYou can:")
        print("  1. Inspect elements using browser DevTools")
        print("  2. Right-click on website/phone/address to see selectors")
        print("  3. Close browser when done\n")
        
        await asyncio.sleep(30)
        
        await browser.close()
        
        print("\n" + "=" * 80)
        print("  DEBUG COMPLETE")
        print("=" * 80)
        print("\nCheck the output above to find working selectors!")
        print("Look for ✅ FOUND lines and use those selectors\n")

if __name__ == "__main__":
    asyncio.run(debug_dom())
