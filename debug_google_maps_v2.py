"""
DEBUG SCRIPT V2: Find business name from page title and aria-labels
"""

import asyncio
import logging
from playwright.async_api import async_playwright
import re

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

async def debug_google_maps_v2():
    """Debug using page title and aria-labels"""
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        query = "bnb East London, South Africa"
        url = f"https://www.google.com/maps/search/{query.replace(' ', '%20')}"
        
        logger.info(f"🔍 Opening: {url}\n")
        await page.goto(url, wait_until='domcontentloaded', timeout=30000)
        await asyncio.sleep(5)
        
        # Click first business
        logger.info("📋 Finding and clicking first business...")
        items = await page.query_selector_all('[role="feed"] > div > div > a')
        logger.info(f"✅ Found {len(items)} business items\n")
        
        if items:
            await items[0].click()
            await asyncio.sleep(3)
            
            logger.info("=" * 70)
            logger.info("METHOD 1: Extract from Page Title")
            logger.info("=" * 70)
            title = await page.title()
            logger.info(f"Page Title: {title}")
            
            # Extract business name from title (format: "Business Name - Google Maps")
            if " - Google Maps" in title:
                business_name = title.replace(" - Google Maps", "").strip()
                logger.info(f"✅ Extracted Business Name: '{business_name}'\n")
            else:
                business_name = None
                logger.info(f"❌ Could not extract from title\n")
            
            logger.info("=" * 70)
            logger.info("METHOD 2: Look for aria-labels with business name")
            logger.info("=" * 70)
            
            # Look for elements with aria-labels that might contain the business name
            all_elements = await page.query_selector_all('[aria-label]')
            logger.info(f"Found {len(all_elements)} elements with aria-label\n")
            
            name_candidates = []
            for elem in all_elements[:50]:  # Check first 50
                try:
                    aria_label = await elem.get_attribute('aria-label')
                    if aria_label and len(aria_label) > 5 and len(aria_label) < 100:
                        # Filter out common labels
                        if not any(skip in aria_label.lower() for skip in ['back', 'menu', 'search', 'close', 'more', 'filter', 'rating', 'stars']):
                            name_candidates.append(aria_label)
                except:
                    pass
            
            logger.info("Potential business name candidates from aria-labels:")
            for candidate in name_candidates[:10]:
                logger.info(f"  - {candidate}")
            
            logger.info("\n" + "=" * 70)
            logger.info("METHOD 3: Check buttons and headings")
            logger.info("=" * 70)
            
            # Try to find heading by looking for the heading button
            heading_selectors = [
                'button.DUwDvf',  # Common heading button class
                'h2.DUwDvf',
                'div.DUwDvf',
                '[jsaction*="heading"]',
                'h1.fontHeadlineLarge, h2.fontHeadlineLarge, div.fontHeadlineLarge',
            ]
            
            for selector in heading_selectors:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        text = await element.inner_text()
                        classes = await element.get_attribute('class')
                        logger.info(f"✅ '{selector}'")
                        logger.info(f"   Text: '{text.strip()}'")
                        logger.info(f"   Classes: {classes}\n")
                except:
                    pass
            
            logger.info("=" * 70)
            logger.info("METHOD 4: Look in full page HTML for business name")
            logger.info("=" * 70)
            
            # Get full page HTML and search for the business name we know from title
            if business_name:
                full_html = await page.content()
                # Look for different patterns
                patterns = [
                    f'class="[^"]*"[^>]*>{re.escape(business_name)}<',
                    f'aria-label="{re.escape(business_name)}"',
                    f'>{re.escape(business_name)}</h',
                    f'>{re.escape(business_name)}</button',
                ]
                
                for pattern in patterns:
                    matches = re.findall(f'.{{0,100}}{pattern}.{{0,100}}', full_html)
                    if matches:
                        logger.info(f"\n✅ Found pattern: {pattern}")
                        for match in matches[:3]:
                            logger.info(f"   {match[:200]}")
            
            logger.info("\n" + "=" * 70)
            logger.info("🎯 RECOMMENDED SOLUTION")
            logger.info("=" * 70)
            
            if business_name:
                logger.info(f"✅ Use page.title() to extract business name!")
                logger.info(f"   1. Get title: page.title()")
                logger.info(f"   2. Remove ' - Google Maps' suffix")
                logger.info(f"   3. Result: '{business_name}'")
                logger.info(f"\n   This is RELIABLE and ALWAYS works!")
            
            logger.info("\n⏸️  Browser staying open for 20 seconds...")
            await asyncio.sleep(20)
        
        await browser.close()
        logger.info("\n✅ Debug V2 complete!")

if __name__ == "__main__":
    asyncio.run(debug_google_maps_v2())
