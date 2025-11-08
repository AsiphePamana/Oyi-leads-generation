"""
DEBUG SCRIPT: Google Maps Playwright Scraper
Tests selectors and email enrichment to find what's broken
"""

import asyncio
import logging
from playwright.async_api import async_playwright
import json

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

async def debug_google_maps():
    """Debug Google Maps scraping to find correct selectors"""
    
    async with async_playwright() as p:
        # Launch browser in headed mode to see what's happening
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        # Search Google Maps
        query = "bnb East London, South Africa"
        url = f"https://www.google.com/maps/search/{query.replace(' ', '%20')}"
        
        logger.info(f"🔍 Opening: {url}")
        await page.goto(url, wait_until='domcontentloaded', timeout=30000)
        await asyncio.sleep(5)  # Wait for results to load
        
        # Find first business and click it
        logger.info("\n📋 STEP 1: Finding business items...")
        items = await page.query_selector_all('[role="feed"] > div > div > a')
        logger.info(f"✅ Found {len(items)} business items")
        
        if items:
            logger.info("\n🖱️  STEP 2: Clicking first business...")
            await items[0].click()
            await asyncio.sleep(3)  # Wait for details to load
            
            logger.info("\n🔍 STEP 3: Testing different selectors for business name...")
            logger.info("=" * 70)
            
            # Test multiple selectors
            selectors_to_test = [
                'h1',
                'div[role="main"] h1',
                'h1.fontHeadlineLarge',
                'div[role="main"] h1.fontHeadlineLarge',
                '[aria-label*="Back to search results"] + div h1',
                'button[data-item-id="title"]',
                'div.fontHeadlineLarge',
                '[data-section-id="overview"] h1',
                'h2.fontHeadlineLarge',
                # Try getting from aria-label
                'button[aria-label]:has-text("Website")',
            ]
            
            results = {}
            for selector in selectors_to_test:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        text = await element.inner_text()
                        text = text.strip()
                        results[selector] = text
                        logger.info(f"✅ '{selector}' → '{text}'")
                    else:
                        logger.info(f"❌ '{selector}' → NOT FOUND")
                except Exception as e:
                    logger.info(f"❌ '{selector}' → ERROR: {e}")
            
            # Dump all h1 elements
            logger.info("\n🔍 STEP 4: Finding ALL h1 elements...")
            logger.info("=" * 70)
            all_h1 = await page.query_selector_all('h1')
            for i, h1 in enumerate(all_h1):
                try:
                    text = await h1.inner_text()
                    classes = await h1.get_attribute('class')
                    parent_html = await h1.evaluate('el => el.parentElement.outerHTML.substring(0, 200)')
                    logger.info(f"\nh1[{i}]:")
                    logger.info(f"  Text: '{text.strip()}'")
                    logger.info(f"  Classes: {classes}")
                    logger.info(f"  Parent: {parent_html}...")
                except:
                    pass
            
            # Try to find the actual business name using the page title
            logger.info("\n🔍 STEP 5: Checking page title and URL...")
            logger.info("=" * 70)
            title = await page.title()
            url = page.url
            logger.info(f"Page Title: {title}")
            logger.info(f"Page URL: {url}")
            
            # Get the HTML of the details panel
            logger.info("\n🔍 STEP 6: Inspecting details panel HTML...")
            logger.info("=" * 70)
            try:
                main_div = await page.query_selector('div[role="main"]')
                if main_div:
                    html = await main_div.inner_html()
                    # Save to file for inspection
                    with open('/tmp/google_maps_details.html', 'w') as f:
                        f.write(html)
                    logger.info("✅ Saved details panel HTML to /tmp/google_maps_details.html")
                    logger.info(f"   First 500 chars: {html[:500]}...")
            except Exception as e:
                logger.info(f"❌ Error getting details panel: {e}")
            
            # Check for phone
            logger.info("\n🔍 STEP 7: Testing phone number extraction...")
            logger.info("=" * 70)
            phone_button = await page.query_selector('button[data-item-id^="phone"]')
            if phone_button:
                phone = await phone_button.inner_text()
                logger.info(f"✅ Found phone: {phone}")
            else:
                logger.info("❌ No phone found")
            
            # Check for website
            logger.info("\n🔍 STEP 8: Testing website extraction...")
            logger.info("=" * 70)
            website_link = await page.query_selector('a[data-item-id="authority"]')
            if website_link:
                website = await website_link.get_attribute('href')
                logger.info(f"✅ Found website: {website}")
            else:
                logger.info("❌ No website found")
            
            # Summary
            logger.info("\n" + "=" * 70)
            logger.info("📊 SUMMARY OF RESULTS")
            logger.info("=" * 70)
            logger.info(json.dumps(results, indent=2))
            
            # Recommendations
            logger.info("\n" + "=" * 70)
            logger.info("💡 RECOMMENDATIONS")
            logger.info("=" * 70)
            
            # Find which selector has the actual business name (not "Results" or "Unknown")
            valid_results = {k: v for k, v in results.items() 
                           if v and v != "Results" and v != "Unknown" and len(v) > 2}
            
            if valid_results:
                logger.info("✅ Working selectors found:")
                for selector, text in valid_results.items():
                    logger.info(f"   - {selector} → '{text}'")
                logger.info(f"\n🎯 BEST SELECTOR: {list(valid_results.keys())[0]}")
            else:
                logger.info("❌ NO valid selectors found!")
                logger.info("   Check /tmp/google_maps_details.html for the HTML structure")
            
            logger.info("\n⏸️  Browser will stay open for 30 seconds for manual inspection...")
            await asyncio.sleep(30)
        
        await browser.close()
        logger.info("\n✅ Debug complete!")

if __name__ == "__main__":
    asyncio.run(debug_google_maps())
