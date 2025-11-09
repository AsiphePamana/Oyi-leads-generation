"""
Google Maps Playwright Scraper
Free scraping with NO API costs!
"""

import asyncio
import logging
import re
from typing import List, Dict, Any, Optional
from playwright.async_api import async_playwright, Page, Browser, Playwright
from urllib.parse import quote, urlparse
import time
import httpx

from app.services.scraping.email_validator_service import get_email_validator_service

logger = logging.getLogger(__name__)


class GoogleMapsPlaywrightScraper:
    """
    Scrape Google Maps using Playwright - FREE, no API costs!
    """
    
    def __init__(self):
        self.email_validator = get_email_validator_service()
        self.browser: Optional[Browser] = None
        self.playwright: Optional[Playwright] = None
        self.max_retries = 3
        self.retry_delay = 2  # seconds
    
    async def __aenter__(self):
        """Context manager entry"""
        await self.start_browser()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        await self.close_browser()
    
    async def start_browser(self):
        """Start Playwright browser"""
        try:
            self.playwright = await async_playwright().start()
            
            # Try system chromium first (avoids download issues)
            # Add network-related args to fix connectivity issues
            browser_args = [
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
                '--ignore-certificate-errors',
                '--disable-gpu',
                '--disable-software-rasterizer',
            ]
            
            try:
                self.browser = await self.playwright.chromium.launch(
                    executable_path='/usr/bin/chromium-browser',
                    headless=True,
                    args=browser_args
                )
                logger.info("✅ Playwright browser started (using system chromium)")
            except Exception as e:
                logger.warning(f"⚠️  System chromium failed, trying Playwright chromium: {e}")
                # Fallback to Playwright's chromium
                self.browser = await self.playwright.chromium.launch(
                    headless=True,
                    args=browser_args
                )
                logger.info("✅ Playwright browser started (using Playwright chromium)")
        except Exception as e:
            logger.error(f"❌ Failed to start browser: {e}")
            raise
    
    async def close_browser(self):
        """Close Playwright browser"""
        try:
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            logger.info("✅ Playwright browser closed")
        except Exception as e:
            logger.error(f"❌ Error closing browser: {e}")
    
    async def search_businesses(
        self,
        query: str,
        location: str,
        max_results: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Search for businesses on Google Maps
        
        Args:
            query: Business type (e.g., "restaurants")
            location: Location (e.g., "New York, NY")
            max_results: Maximum number of results
            
        Returns:
            List of business data dictionaries
        """
        logger.info(f"🔍 Searching Google Maps: {query} in {location}")
        
        if not self.browser:
            await self.start_browser()
        
        try:
            page = await self.browser.new_page()
            
            # Set user agent to avoid detection
            await page.set_extra_http_headers({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            })
            
            # Build search URL
            search_query = f"{query} {location}"
            maps_url = f"https://www.google.com/maps/search/{quote(search_query)}"
            
            logger.info(f"📍 Navigating to: {maps_url}")
            await page.goto(maps_url, wait_until='domcontentloaded', timeout=30000)
            
            # Wait for results to load
            await asyncio.sleep(3)
            
            # Scroll to load more results
            await self._scroll_results(page, max_results)
            
            # Extract business data
            businesses = await self._extract_business_list(page, max_results)
            
            logger.info(f"✅ Found {len(businesses)} businesses")
            
            await page.close()
            
            return businesses
            
        except Exception as e:
            logger.error(f"❌ Error searching Google Maps: {e}")
            if 'page' in locals():
                await page.close()
            return []
    
    async def _scroll_results(self, page: Page, target_count: int):
        """Scroll the results panel to load more businesses"""
        try:
            # Find the scrollable results container
            scrollable_div = await page.query_selector('[role="feed"]')
            
            if not scrollable_div:
                logger.warning("Could not find scrollable results container")
                return
            
            for i in range(10):  # Scroll up to 10 times
                # Scroll down
                await scrollable_div.evaluate('el => el.scrollTop = el.scrollHeight')
                await asyncio.sleep(1)
                
                # Check if we have enough results
                items = await page.query_selector_all('[role="feed"] > div')
                if len(items) >= target_count:
                    break
                    
            logger.info(f"Scrolled results, loaded {len(items)} items")
            
        except Exception as e:
            logger.warning(f"Error scrolling results: {e}")
    
    async def _extract_business_list(self, page: Page, max_results: int) -> List[Dict[str, Any]]:
        """Extract business data from the results list"""
        businesses = []
        
        try:
            # Wait for results
            await page.wait_for_selector('[role="feed"]', timeout=10000)
            
            # Get all business items
            items = await page.query_selector_all('[role="feed"] > div > div > a')
            
            logger.info(f"Found {len(items)} business items")
            
            for i, item in enumerate(items[:max_results]):
                try:
                    # Click on the business to open details
                    await item.click()
                    await asyncio.sleep(3)  # Wait for details to load (increased from 2s)
                    
                    # Extract business data
                    business_data = await self._extract_business_details(page)
                    
                    if business_data:
                        businesses.append(business_data)
                        logger.info(f"✅ Extracted: {business_data.get('name', 'Unknown')}")
                    
                except Exception as e:
                    logger.warning(f"Error extracting business {i+1}: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"Error extracting business list: {e}")
        
        return businesses
    
    async def _extract_business_details(self, page: Page) -> Optional[Dict[str, Any]]:
        """Extract detailed information for a single business"""
        try:
            # Wait for page to load
            await asyncio.sleep(1)
            
            # Extract name from page title (MOST RELIABLE METHOD)
            # Google Maps format: "Business Name - Google Maps"
            name = "Unknown"
            try:
                title = await page.title()
                if title and " - Google Maps" in title:
                    name = title.replace(" - Google Maps", "").strip()
                    logger.debug(f"Extracted name from title: {name}")
            except Exception as e:
                logger.warning(f"Could not extract name from title: {e}")
                name = "Unknown"
            
            # Extract rating
            rating = None
            rating_element = await page.query_selector('[role="img"][aria-label*="stars"]')
            if rating_element:
                aria_label = await rating_element.get_attribute('aria-label')
                rating_match = re.search(r'([\d.]+)\s*stars', aria_label or '')
                if rating_match:
                    rating = float(rating_match.group(1))
            
            # Extract address
            address_button = await page.query_selector('button[data-item-id="address"]')
            address = None
            if address_button:
                address_text = await address_button.inner_text()
                address = address_text.strip()
            
            # Extract phone
            phone_button = await page.query_selector('button[data-item-id^="phone"]')
            phone = None
            if phone_button:
                phone_text = await phone_button.inner_text()
                phone = phone_text.strip()
                logger.debug(f"✅ Found phone for {name}: {phone}")
            else:
                logger.debug(f"❌ No phone button found for {name}")
            
            # Extract website
            website_link = await page.query_selector('a[data-item-id="authority"]')
            website = None
            if website_link:
                href = await website_link.get_attribute('href')
                # Clean up Google redirect URL
                if href and '/url?q=' in href:
                    import urllib.parse
                    parsed = urllib.parse.urlparse(href)
                    params = urllib.parse.parse_qs(parsed.query)
                    if 'q' in params:
                        website = params['q'][0]
                    else:
                        website = href
                else:
                    website = href
                logger.debug(f"✅ Found website for {name}: {website}")
            else:
                logger.debug(f"❌ No website link found for {name}")
            
            # Extract category
            category_button = await page.query_selector('button[jsaction*="category"]')
            category = None
            if category_button:
                category = await category_button.inner_text()
            
            # Extract business status (Open/Closed)
            is_open = True  # Default to open
            is_permanently_closed = False
            
            # Check for "Permanently closed" label
            permanently_closed = await page.query_selector('span:has-text("Permanently closed")')
            if permanently_closed:
                is_permanently_closed = True
                is_open = False
                logger.info(f"⚠️  Business permanently closed: {name}")
            
            # Check for "Temporarily closed" label  
            temp_closed = await page.query_selector('span:has-text("Temporarily closed")')
            if temp_closed and not is_permanently_closed:
                is_open = False
                logger.info(f"⚠️  Business temporarily closed: {name}")
            
            # If closed, skip this business
            if not is_open:
                logger.info(f"⏭️  Skipping closed business: {name}")
                return None
            
            business_data = {
                'business_name': name,  # Use business_name for consistency with scraping task
                'name': name,  # Keep for backward compatibility
                'rating': rating,
                'address': address,
                'phone': phone,
                'website': website,
                'category': category,
                'email': None,  # Will be enriched later
                'is_open': is_open,
            }
            
            logger.info(f"📊 Extracted business: {name}")
            return business_data
            
        except Exception as e:
            logger.error(f"Error extracting business details: {e}")
            return None
    
    async def enrich_with_email(self, business: Dict[str, Any]) -> Dict[str, Any]:
        """
        Try to find email address for a business
        1. If website exists: Visit website and extract email
        2. If no website: Search online for business email using name + location
        
        Args:
            business: Business data dictionary
            
        Returns:
            Updated business dictionary with email
        """
        business_name = business.get('business_name') or business.get('name') or 'Unknown'
        website = business.get('website')
        address = business.get('address') or ''
        phone = business.get('phone') or ''
        
        # Method 1: If website exists, scrape it
        if website:
            logger.info(f"🔍 Method 1: Scraping website for {business_name}")
            email = await self._find_email_from_website(business_name, website)
            if email:
                business['email'] = email
                business['email_source'] = 'website'
                return business
        
        # Method 2: Search for business email online (even without website)
        logger.info(f"🔍 Method 2: Searching for {business_name} email online")
        email = await self._search_business_email(business_name, address, phone)
        if email:
            business['email'] = email
            business['email_source'] = 'online_search'
            return business
        
        logger.debug(f"❌ {business_name}: No email found")
        return business
    
    async def _find_email_from_website(self, business_name: str, website: str) -> Optional[str]:
        """Find email by visiting business website"""
        
        try:
            # Try httpx first (much faster)
            email = await self._extract_email_with_httpx(website)
            
            if email:
                # Validate email
                validation = self.email_validator.validate_email_syntax(email)
                if validation['valid']:
                    logger.info(f"✅ {business_name}: Found email via httpx: {validation['email']}")
                    return validation['email']
            
            # Fallback to Playwright for dynamic content
            logger.debug(f"No email via httpx for {business_name}, trying Playwright...")
            email = await self._extract_email_with_playwright(website)
            
            if email:
                # Validate email
                validation = self.email_validator.validate_email_syntax(email)
                if validation['valid']:
                    logger.info(f"✅ {business_name}: Found email via Playwright: {validation['email']}")
                    return validation['email']
            
        except Exception as e:
            logger.debug(f"Error finding email from website: {e}")
        
        return None
    
    async def _search_business_email(self, business_name: str, address: str, phone: str) -> Optional[str]:
        """
        Search for business email online using business name and location
        Uses httpx to search and extract emails even without a website URL
        """
        try:
            # Clean business name for search
            search_query = f'"{business_name}" email contact'
            if address:
                # Add location to search
                location_parts = address.split(',')
                if location_parts:
                    city = location_parts[0].strip()
                    search_query += f' {city}'
            
            logger.debug(f"Searching Google for: {search_query}")
            
            # Search Google for business email
            search_url = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"
            
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:  # 15s for search
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                response = await client.get(search_url, headers=headers)
                
                if response.status_code == 200:
                    # Extract emails from search results
                    emails = self.email_validator.extract_emails_from_text(response.text)
                    
                    if emails:
                        logger.debug(f"Found {len(emails)} potential emails in search results")
                        
                        # Validate and return first valid email
                        for email in emails:
                            validation = self.email_validator.validate_email_syntax(email)
                            if validation['valid']:
                                # Additional check: email should relate to business
                                email_domain = email.split('@')[1].lower() if '@' in email else ''
                                business_name_parts = business_name.lower().replace(' ', '').replace('-', '')
                                
                                # Skip generic domains that don't match business
                                generic_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']
                                if email_domain in generic_domains:
                                    # Only accept if it's specifically mentioned with the business
                                    continue
                                
                                logger.info(f"✅ {business_name}: Found email via online search: {validation['email']}")
                                return validation['email']
                
        except Exception as e:
            logger.debug(f"Error searching for business email: {e}")
        
        return None
    
    async def _extract_email_with_httpx(self, website: str) -> Optional[str]:
        """Extract email using httpx (faster than Playwright)"""
        try:
            logger.info(f"  → Trying httpx for: {website}")
            async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:  # Increased from 10s to 30s
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                response = await client.get(website, headers=headers)
                logger.info(f"  → httpx response: {response.status_code}, size: {len(response.text)} chars")
                
                if response.status_code == 200:
                    # Extract emails from HTML
                    emails = self.email_validator.extract_emails_from_text(response.text)
                    logger.info(f"  → extract_emails_from_text returned: {emails}")
                    
                    if emails:
                        logger.info(f"📧 Found {len(emails)} email(s) with httpx: {emails}")
                        # Return first valid email
                        for email in emails:
                            validation = self.email_validator.validate_email_syntax(email)
                            logger.info(f"  → Validation for {email}: {validation}")
                            if validation['valid']:
                                logger.info(f"  ✅ Returning valid email: {validation['email']}")
                                return validation['email']
                    else:
                        logger.info(f"  → No emails extracted from HTML")
                    
                    # Try contact page
                    if '/contact' not in website:
                        contact_url = website.rstrip('/') + '/contact'
                        try:
                            contact_response = await client.get(contact_url, headers=headers)
                            if contact_response.status_code == 200:
                                emails = self.email_validator.extract_emails_from_text(contact_response.text)
                                if emails:
                                    for email in emails:
                                        validation = self.email_validator.validate_email_syntax(email)
                                        if validation['valid']:
                                            logger.info(f"📧 Found email on contact page: {validation['email']}")
                                            return validation['email']
                        except:
                            pass
                            
        except Exception as e:
            logger.debug(f"httpx extraction failed: {e}")
        
        return None
    
    async def _extract_email_with_playwright(self, website: str) -> Optional[str]:
        """Extract email using Playwright (for dynamic content)"""
        try:
            page = await self.browser.new_page()
            
            # Visit website
            await page.goto(website, wait_until='domcontentloaded', timeout=30000)  # Increased from 15s to 30s
            await asyncio.sleep(2)
            
            # Get page content
            content = await page.content()
            
            # Extract emails from content
            emails = self.email_validator.extract_emails_from_text(content)
            
            if emails:
                # Validate and return first valid email
                for email in emails:
                    validation = self.email_validator.validate_email_syntax(email)
                    if validation['valid']:
                        await page.close()
                        return validation['email']
            
            # Try contact page
            contact_email = await self._check_contact_page_playwright(page, website)
            await page.close()
            return contact_email
            
        except Exception as e:
            logger.debug(f"Playwright extraction failed: {e}")
        
        return None
    
    async def _check_contact_page_playwright(self, page: Page, website: str) -> Optional[str]:
        """Try to find email on contact page using Playwright"""
        try:
            # Look for contact page link
            contact_links = await page.query_selector_all('a[href*="contact"]')
            
            if not contact_links:
                return None
            
            # Click first contact link
            await contact_links[0].click()
            await asyncio.sleep(2)
            
            # Extract emails from contact page
            content = await page.content()
            emails = self.email_validator.extract_emails_from_text(content)
            
            if emails:
                # Validate and return first valid email
                for email in emails:
                    validation = self.email_validator.validate_email_syntax(email)
                    if validation['valid']:
                        logger.info(f"✅ Found email on contact page: {validation['email']}")
                        return validation['email']
            
        except Exception as e:
            logger.debug(f"Could not check contact page: {e}")
        
        return None
    
    async def scrape_with_enrichment(
        self,
        query: str,
        location: str,
        max_results: int = 20,
        enrich_emails: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Complete scraping workflow with email enrichment
        
        Args:
            query: Business type
            location: Location
            max_results: Maximum results
            enrich_emails: Whether to enrich with emails
            
        Returns:
            List of enriched business data
        """
        logger.info(f"🚀 Starting Google Maps scraping: {query} in {location}")
        
        # Search businesses
        businesses = await self.search_businesses(query, location, max_results)
        
        if not businesses:
            logger.warning("No businesses found")
            return []
        
        # Enrich with emails if requested
        if enrich_emails:
            logger.info(f"📧 Enriching {len(businesses)} businesses with emails...")
            
            enriched_businesses = []
            for i, business in enumerate(businesses):
                try:
                    # Log BEFORE enrichment
                    business_name = business.get('business_name') or business.get('name') or 'Unknown'
                    logger.debug(f"[{i+1}/{len(businesses)}] BEFORE enrichment: {business_name} - Email: {business.get('email')}")
                    
                    # Enrich and ensure we capture the returned business with email
                    enriched_business = await self.enrich_with_email(business)
                    enriched_businesses.append(enriched_business)
                    
                    # Log AFTER enrichment
                    logger.debug(f"[{i+1}/{len(businesses)}] AFTER enrichment: {business_name} - Email: {enriched_business.get('email')}")
                    
                    # Summary log
                    if enriched_business.get('email'):
                        logger.info(f"✅ Business {i+1}/{len(businesses)}: {enriched_business.get('business_name')} - Email: {enriched_business.get('email')}")
                    else:
                        logger.info(f"❌ Business {i+1}/{len(businesses)}: {enriched_business.get('business_name')} - No email")
                    
                    await asyncio.sleep(1)  # Rate limiting
                except Exception as e:
                    logger.warning(f"Error enriching business {i+1}: {e}")
                    # Still add the business even if enrichment failed
                    enriched_businesses.append(business)
            
            businesses = enriched_businesses
            
            # Verify emails are in the list
            logger.info("\n🔍 VERIFICATION: Checking final enriched_businesses list...")
            for i, b in enumerate(businesses[:5]):  # Check first 5
                logger.info(f"  [{i+1}] {b.get('business_name')} - Email: {b.get('email')} - Phone: {b.get('phone')}")
        
        # Count results with emails
        with_emails = sum(1 for b in businesses if b.get('email'))
        logger.info(f"✅ Scraping complete: {len(businesses)} businesses, {with_emails} with emails")
        
        return businesses


# Singleton
_scraper = None


async def get_google_maps_playwright_scraper() -> GoogleMapsPlaywrightScraper:
    """Get or create Google Maps Playwright scraper instance"""
    global _scraper
    if _scraper is None:
        _scraper = GoogleMapsPlaywrightScraper()
        await _scraper.start_browser()
    return _scraper
