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
import smtplib
import socket
import dns.resolver
import psutil
import gc

from app.services.scraping.email_validator_service import get_email_validator_service
from app.services.scraping.whois_dns_mining import get_whois_dns_miner

# Optional import for better HTML parsing
try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.debug("BeautifulSoup4 not available - using regex-only email extraction")

logger = logging.getLogger(__name__)


class GoogleMapsPlaywrightScraper:
    """
    Scrape Google Maps using Playwright - FREE, no API costs!
    """
    
    def __init__(self):
        self.email_validator = get_email_validator_service()
        self.whois_dns_miner = get_whois_dns_miner(self.email_validator)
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
            
            # Use Playwright's chromium directly (installed in Dockerfile)
            # No need to try system chromium first - Playwright's version is reliable
            self.browser = await self.playwright.chromium.launch(
                headless=True,
                args=browser_args
            )
            logger.info("✅ Playwright browser started")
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
            
            # Build search URL with more specific location targeting
            # Use "in" to be more specific about location constraint
            search_query = f"{query} in {location}"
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
        # Limit concurrent operations
        async with self.email_finding_semaphore:
            # Check memory usage
            await self._check_memory_usage()
            """
            Enhanced email enrichment with website discovery and multi-engine search
            1. If website exists: Visit website and extract email
            2. If no website: Try to discover missing website using search engines
            3. Search for business email using DuckDuckGo → Bing → Google fallback
        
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
                logger.info(f"🔍 Method 1: Scraping existing website for {business_name}")
                email = await self._find_email_from_website(business_name, website)
                if email:
                    business['email'] = email
                    business['email_source'] = 'website'
                    return business
        
            # Method 2: Try to discover missing website
            if not website:
                logger.info(f"🔍 Method 2: Discovering missing website for {business_name}")
                discovered_website = await self._discover_missing_website(business_name, address, phone)
                if discovered_website:
                    business['website'] = discovered_website
                    business['website_source'] = 'discovered'
                    logger.info(f"✅ {business_name}: Discovered website: {discovered_website}")
                
                    # Try to get email from discovered website
                    email = await self._find_email_from_website(business_name, discovered_website)
                    if email:
                        business['email'] = email
                        business['email_source'] = 'discovered_website'
                        return business
        
            # Method 3: FREE Domain pattern generation (if we have a website)
            website_to_check = business.get('website') or discovered_website
            if website_to_check:
                logger.info(f"🔍 Method 3: FREE domain pattern generation for {business_name}")
                email = await self._generate_and_validate_email_patterns(business_name, website_to_check)
                if email:
                    business['email'] = email
                    business['email_source'] = 'domain_pattern'
                    return business
        
            # Method 4: FREE Business directory mining
            logger.info(f"🔍 Method 4: FREE business directory mining for {business_name}")
            email = await self._mine_business_directories(business_name, address, phone)
            if email:
                business['email'] = email
                business['email_source'] = 'directory_mining'
                return business
        
            # Method 5: FREE Social media mining
            logger.info(f"🔍 Method 5: FREE social media mining for {business_name}")
            email = await self._mine_social_media(business_name, address, phone)
            if email:
                business['email'] = email
                business['email_source'] = 'social_media'
                return business
        
            # Method 6: FREE WHOIS/DNS Mining
            # Only try if business has a website
            website_to_check = business.get('website') or discovered_website
            if website_to_check:
                logger.info(f"🔍 Method 6: FREE WHOIS/DNS Mining for {business_name}")
                email = await self._mine_whois_dns_records(business_name, website_to_check)
                if email:
                    business['email'] = email
                    business['email_source'] = 'whois_dns'
                    return business
        
            # Method 7: Enhanced multi-engine search for business email
            logger.info(f"🔍 Method 7: Multi-engine search for {business_name} email")
            email = await self._search_business_email_enhanced(business_name, address, phone)
            if email:
                business['email'] = email
                business['email_source'] = 'multi_engine_search'
                return business
        
            logger.debug(f"❌ {business_name}: No email found after all methods")
            return business
    
    async def _find_email_from_website(self, business_name: str, website: str) -> Optional[str]:
        # Check memory usage
        await self._check_memory_usage()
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
    
    async def _discover_missing_website(self, business_name: str, address: str, phone: str) -> Optional[str]:
        """
        Discover missing website using multi-engine search
        Searches DuckDuckGo, Bing, and Google for business website
        """
        try:
            # Extract city from address for better search
            city = ''
            if address:
                location_parts = address.split(',')
                if location_parts:
                    city = location_parts[0].strip()
            
            # Define search queries for website discovery
            search_queries = [
                f'"{business_name}" {city} website official site',
                f'"{business_name}" {phone} website',
                f'"{business_name}" {address} official website'
            ]
            
            # Try each search engine
            search_engines = [
                {
                    'name': 'DuckDuckGo',
                    'url': 'https://duckduckgo.com/html/?q={query}',
                    'result_selector': '.result__title a',
                    'advantages': ['Bot-friendly', 'No rate limiting', 'No CAPTCHA']
                },
                {
                    'name': 'Bing',
                    'url': 'https://www.bing.com/search?q={query}',
                    'result_selector': '.b_algo h2 a',
                    'advantages': ['Less aggressive blocking', 'Good results']
                },
                {
                    'name': 'Google',
                    'url': 'https://www.google.com/search?q={query}',
                    'result_selector': 'h3 a',
                    'advantages': ['Best results', 'Most comprehensive']
                }
            ]
            
            for query in search_queries:
                for engine in search_engines:
                    try:
                        website = await self._search_for_website_with_engine(engine, query, business_name)
                        if website:
                            logger.info(f"✅ Found website via {engine['name']}: {website}")
                            return website
                    except Exception as e:
                        logger.debug(f"{engine['name']} website search failed: {e}")
                        continue
                        
        except Exception as e:
            logger.debug(f"Error discovering missing website: {e}")
        
        return None
    
    async def _search_for_website_with_engine(self, engine: dict, query: str, business_name: str) -> Optional[str]:
        """
        Search for website using specific search engine
        """
        try:
            search_url = engine['url'].format(query=query.replace(' ', '+'))
            logger.debug(f"Searching {engine['name']} for website: {query}")
            
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
                
                response = await client.get(search_url, headers=headers)
                
                if response.status_code == 200:
                    # Extract potential websites from search results
                    websites = self._extract_websites_from_search_results(response.text, business_name)
                    
                    if websites:
                        # Return first valid business website
                        for website in websites:
                            if self._is_valid_business_website(website, business_name):
                                return website
                                
        except Exception as e:
            logger.debug(f"Error searching {engine['name']}: {e}")
        
        return None
    
    def _extract_websites_from_search_results(self, html_content: str, business_name: str) -> List[str]:
        """
        Extract potential business websites from search results HTML
        """
        import re
        
        # Pattern to find URLs in search results
        url_patterns = [
            r'href="(https?://[^"]+)"',
            r'href=\'(https?://[^\']+)\'',
            r'(https?://[^\s<>"]+)'
        ]
        
        websites = set()
        
        for pattern in url_patterns:
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            for match in matches:
                # Clean up URL
                url = match.strip()
                if url.startswith('http'):
                    # Remove search engine redirects and tracking
                    if 'google.com/url?' in url:
                        # Extract actual URL from Google redirect
                        url_match = re.search(r'url=([^&]+)', url)
                        if url_match:
                            import urllib.parse
                            url = urllib.parse.unquote(url_match.group(1))
                    
                    # Filter out search engines and irrelevant sites
                    excluded_domains = [
                        'google.com', 'bing.com', 'duckduckgo.com', 'yahoo.com',
                        'facebook.com', 'twitter.com', 'linkedin.com', 'instagram.com',
                        'youtube.com', 'wikipedia.org', 'yelp.com'
                    ]
                    
                    if not any(domain in url.lower() for domain in excluded_domains):
                        websites.add(url)
        
        return list(websites)[:5]  # Return top 5 potential websites
    
    def _is_valid_business_website(self, website: str, business_name: str) -> bool:
        """
        Check if a website is likely the official business website
        """
        try:
            from urllib.parse import urlparse
            
            parsed = urlparse(website)
            domain = parsed.netloc.lower()
            
            # Remove www. prefix
            domain = domain.replace('www.', '')
            
            # Clean business name for comparison
            clean_business = business_name.lower().replace(' ', '').replace('-', '').replace('&', 'and')
            
            # Check if domain contains business name parts
            business_words = clean_business.split()
            domain_words = domain.replace('.', ' ').replace('-', ' ').split()
            
            # If any significant business word is in domain, it's likely valid
            for word in business_words:
                if len(word) > 3 and word in domain:  # Only check words longer than 3 chars
                    return True
            
            # Additional checks for common business website patterns
            if any(ext in domain for ext in ['.com', '.net', '.org', '.biz']):
                return True
                
        except Exception as e:
            logger.debug(f"Error validating website {website}: {e}")
        
        return False
    
    async def _search_business_email_enhanced(self, business_name: str, address: str, phone: str) -> Optional[str]:
        """
        Enhanced multi-engine search for business email
        Uses DuckDuckGo → Bing → Google fallback for better success rate
        """
        try:
            # Extract city from address
            city = ''
            if address:
                location_parts = address.split(',')
                if location_parts:
                    city = location_parts[0].strip()
            
            # Define search engines with their characteristics
            search_engines = [
                {
                    'name': 'DuckDuckGo',
                    'url': 'https://duckduckgo.com/html/?q={query}',
                    'advantages': ['Bot-friendly', 'No rate limiting']
                },
                {
                    'name': 'Bing',
                    'url': 'https://www.bing.com/search?q={query}',
                    'advantages': ['Less blocking', 'Good results']
                },
                {
                    'name': 'Google',
                    'url': 'https://www.google.com/search?q={query}',
                    'advantages': ['Comprehensive results']
                }
            ]
            
            # Define search queries
            search_queries = [
                f'"{business_name}" email contact {city}',
                f'"{business_name}" {phone} email',
                f'"{business_name}" {address} contact email'
            ]
            
            # Try each search engine with each query
            for query in search_queries:
                for engine in search_engines:
                    try:
                        logger.debug(f"Searching {engine['name']} for: {query}")
                        email = await self._search_email_with_engine(engine, query, business_name)
                        if email:
                            logger.info(f"✅ {business_name}: Found email via {engine['name']}: {email}")
                            return email
                    except Exception as e:
                        logger.debug(f"{engine['name']} email search failed: {e}")
                        continue
                        
        except Exception as e:
            logger.debug(f"Error in enhanced email search: {e}")
        
        return None
    
    async def _search_email_with_engine(self, engine: dict, query: str, business_name: str) -> Optional[str]:
        """
        Search for email using specific search engine
        """
        try:
            search_url = engine['url'].format(query=query.replace(' ', '+'))
            
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
                
                response = await client.get(search_url, headers=headers)
                
                if response.status_code == 200:
                    # Extract emails from search results
                    emails = self.email_validator.extract_emails_from_text(response.text)
                    
                    if emails:
                        logger.debug(f"Found {len(emails)} potential emails in {engine['name']} results")
                        
                        # Validate and return first business-related email
                        for email in emails:
                            validation = self.email_validator.validate_email_syntax(email)
                            if validation['valid']:
                                if self._is_business_related_email(email, business_name):
                                    return validation['email']
                                    
        except Exception as e:
            logger.debug(f"Error searching {engine['name']}: {e}")
        
        return None
    
    def _is_business_related_email(self, email: str, business_name: str) -> bool:
        """
        Check if email is likely related to the business
        """
        try:
            email_domain = email.split('@')[1].lower() if '@' in email else ''
            email_local = email.split('@')[0].lower() if '@' in email else ''
            
            # Clean business name for comparison
            clean_business = business_name.lower().replace(' ', '').replace('-', '').replace('&', 'and')
            business_words = clean_business.split()
            
            # Skip obvious generic domains unless they contain business name
            generic_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']
            if email_domain in generic_domains:
                # Only accept if email local part contains business name
                for word in business_words:
                    if len(word) > 3 and word in email_local:
                        return True
                return False
            
            # Check if domain contains business name parts
            for word in business_words:
                if len(word) > 3 and word in email_domain:
                    return True
            
            # Check for common business email patterns
            business_patterns = ['info@', 'contact@', 'hello@', 'sales@', 'support@']
            if any(pattern in email.lower() for pattern in business_patterns):
                return True
                
        except Exception as e:
            logger.debug(f"Error checking business email relation: {e}")
        
        return True  # Default to accepting if we can't determine
    
    def _extract_domain_from_website(self, website: str) -> Optional[str]:
        """
        Extract clean domain from website URL
        """
        try:
            from urllib.parse import urlparse
            
            # Add protocol if missing
            if not website.startswith(('http://', 'https://')):
                website = 'https://' + website
            
            parsed = urlparse(website)
            domain = parsed.netloc.lower()
            
            # Remove www. prefix
            domain = domain.replace('www.', '')
            
            return domain if domain else None
            
        except Exception as e:
            logger.debug(f"Error extracting domain from {website}: {e}")
            return None
    
    def _generate_email_patterns(self, business_name: str, domain: str) -> List[str]:
        """
        Generate common email patterns for business - COMPLETELY FREE
        """
        try:
            # Clean business name for email generation
            clean_name = business_name.lower().strip()
            clean_name = clean_name.replace(' & ', 'and').replace('&', 'and')
            clean_name = clean_name.replace(' ', '').replace('-', '').replace('.', '')
            clean_name = clean_name.replace("'", '').replace('"', '')
            
            # Generate various business name variations
            name_variations = [
                clean_name,
                clean_name[:10] if len(clean_name) > 10 else clean_name,  # Truncated
                ''.join([word[0] for word in business_name.split()]),  # Initials
            ]
            
            # Common business email patterns (ordered by likelihood)
            patterns = [
                # Most common business emails
                f"info@{domain}",
                f"contact@{domain}", 
                f"hello@{domain}",
                f"sales@{domain}",
                f"support@{domain}",
                f"admin@{domain}",
                f"office@{domain}",
                f"mail@{domain}",
                f"team@{domain}",
                f"help@{domain}",
                f"service@{domain}",
                f"customer@{domain}",
                f"inquiry@{domain}",
                f"business@{domain}",
                f"general@{domain}",
                
                # Business name variations
                f"{clean_name}@{domain}",
                f"{name_variations[1]}@{domain}" if len(name_variations) > 1 else None,
                f"{name_variations[2]}@{domain}" if len(name_variations) > 2 else None,
                
                # Department-specific emails
                f"marketing@{domain}",
                f"orders@{domain}",
                f"booking@{domain}",
                f"reservations@{domain}",
                f"appointments@{domain}",
                
                # Owner/management emails
                f"owner@{domain}",
                f"manager@{domain}",
                f"director@{domain}",
                f"ceo@{domain}",
                
                # Location-specific (if business has location words)
                f"main@{domain}",
                f"headquarters@{domain}",
                f"hq@{domain}"
            ]
            
            # Filter out None values and duplicates
            patterns = list(dict.fromkeys([p for p in patterns if p]))
            
            logger.debug(f"Generated {len(patterns)} email patterns for {business_name}")
            return patterns
            
        except Exception as e:
            logger.debug(f"Error generating email patterns: {e}")
            return []
    
    async def _validate_email_smtp_free(self, email: str) -> bool:
        """
        Validate email exists using FREE SMTP verification
        No API costs - uses direct SMTP connection
        """
        try:
            import smtplib
            import socket
            import dns.resolver
            
            domain = email.split('@')[1]
            
            # Get MX record for domain
            try:
                mx_records = dns.resolver.resolve(domain, 'MX')
                mx_host = str(mx_records[0].exchange).rstrip('.')
            except:
                logger.debug(f"No MX record found for {domain}")
                return False
            
            # Connect to SMTP server with timeout
            try:
                server = smtplib.SMTP(timeout=10)
                server.connect(mx_host, 25)
                server.helo('example.com')
                server.mail('test@example.com')
                
                # Check if email exists
                code, message = server.rcpt(email)
                server.quit()
                
                # 250 = email exists, 550 = doesn't exist
                is_valid = code == 250
                
                if is_valid:
                    logger.debug(f"✅ Email validated via SMTP: {email}")
                else:
                    logger.debug(f"❌ Email rejected by SMTP: {email} (code: {code})")
                    
                return is_valid
                
            except (socket.timeout, socket.error, smtplib.SMTPException) as e:
                logger.debug(f"SMTP validation failed for {email}: {e}")
                return False  # Assume invalid if can't verify
                
        except Exception as e:
            logger.debug(f"Error validating email {email}: {e}")
            return False
    
    async def _generate_and_validate_email_patterns(self, business_name: str, website: str) -> Optional[str]:
        """
        Generate email patterns and validate them - COMPLETELY FREE
        """
        try:
            # Extract domain from website
            domain = self._extract_domain_from_website(website)
            if not domain:
                logger.debug(f"Could not extract domain from {website}")
                return None
            
            logger.info(f"  → Generating patterns for domain: {domain}")
            
            # Generate email patterns
            patterns = self._generate_email_patterns(business_name, domain)
            
            if not patterns:
                logger.debug(f"No patterns generated for {business_name}")
                return None
            
            logger.info(f"  → Testing {len(patterns)} email patterns...")
            
            # Test patterns in order of likelihood
            for i, pattern in enumerate(patterns, 1):
                logger.debug(f"  → Testing pattern {i}/{len(patterns)}: {pattern}")
                
                try:
                    # First do basic syntax validation
                    syntax_validation = self.email_validator.validate_email_syntax(pattern)
                    if not syntax_validation['valid']:
                        logger.debug(f"    ❌ Invalid syntax: {pattern}")
                        continue
                    
                    # Then do SMTP validation (free but slower)
                    if await self._validate_email_smtp_free(pattern):
                        logger.info(f"  ✅ Found valid email pattern: {pattern}")
                        return pattern
                    else:
                        logger.debug(f"    ❌ SMTP validation failed: {pattern}")
                        
                except Exception as e:
                    logger.debug(f"    ⚠️ Error testing pattern {pattern}: {e}")
                    continue
                
                # Add small delay to avoid overwhelming SMTP servers
                await asyncio.sleep(0.5)
            
            logger.debug(f"No valid email patterns found for {business_name}")
            return None
            
        except Exception as e:
            logger.debug(f"Error in pattern generation and validation: {e}")
            return None
    
    def _get_business_directories(self) -> List[Dict[str, Any]]:
        """
        Get list of FREE business directories to mine - NO API COSTS
        """
        return [
            {
                'name': 'Yellow Pages',
                'url': 'https://www.yellowpages.com/search?search_terms={business}&geo_location_terms={location}',
                'email_selectors': ['.contact-info a[href^="mailto:"]', '.email-address', '.contact-email'],
                'phone_selectors': ['.phones', '.phone', '.contact-phone'],
                'website_selectors': ['.track-visit-website', '.website-link a', '.business-website'],
                'priority': 'high'
            },
            {
                'name': 'White Pages',
                'url': 'https://www.whitepages.com/business/search?business_name={business}&where={location}',
                'email_selectors': ['.email', 'a[href^="mailto:"]', '.contact-email'],
                'phone_selectors': ['.phone-number', '.phone', '.contact-phone'],
                'website_selectors': ['.website a', '.business-website', '.website-link'],
                'priority': 'high'
            },
            {
                'name': 'Superpages',
                'url': 'https://www.superpages.com/search?search_terms={business}&geo_location_terms={location}',
                'email_selectors': ['.email-address', 'a[href^="mailto:"]', '.contact-info .email'],
                'phone_selectors': ['.phone', '.phone-number', '.contact-phone'],
                'website_selectors': ['.website-link', '.business-website a'],
                'priority': 'medium'
            },
            {
                'name': 'Manta',
                'url': 'https://www.manta.com/search?search={business}&location={location}',
                'email_selectors': ['.email', '.contact-email', 'a[href^="mailto:"]'],
                'phone_selectors': ['.phone-number', '.phone'],
                'website_selectors': ['.website a', '.company-website'],
                'priority': 'medium'
            },
            {
                'name': 'Better Business Bureau',
                'url': 'https://www.bbb.org/search?find_country=USA&find_text={business}&find_type=accredited&page=1&sort=Relevance',
                'email_selectors': ['.email-address', '.contact-email', 'a[href^="mailto:"]'],
                'phone_selectors': ['.phone-number', '.phone'],
                'website_selectors': ['.website-url a', '.business-website'],
                'priority': 'high'
            },
            {
                'name': 'Bizapedia',
                'url': 'https://www.bizapedia.com/search?q={business}+{location}',
                'email_selectors': ['.email', 'a[href^="mailto:"]'],
                'phone_selectors': ['.phone'],
                'website_selectors': ['.website a'],
                'priority': 'low'
            }
        ]
    
    def _clean_location_for_search(self, address: str) -> str:
        """
        Clean and format location for directory searches
        """
        if not address:
            return ''
        
        # Extract city and state from address
        parts = address.split(',')
        if len(parts) >= 2:
            # Get city (first part after street)
            city = parts[-2].strip() if len(parts) > 2 else parts[0].strip()
            # Get state (last part)
            state = parts[-1].strip()
            return f"{city}, {state}"
        
        return address.strip()
    
    def _generate_directory_search_queries(self, business_name: str, address: str, phone: str) -> List[Dict[str, str]]:
        """
        Generate search query variations for business directories
        """
        location = self._clean_location_for_search(address)
        
        # Clean business name variations
        clean_business = business_name.strip()
        business_variations = [
            clean_business,
            clean_business.replace('&', 'and'),
            clean_business.replace(' LLC', '').replace(' Inc', '').replace(' Corp', ''),
            clean_business.split()[0] if ' ' in clean_business else clean_business  # First word only
        ]
        
        queries = []
        for business in business_variations:
            if business:
                queries.append({
                    'business': business,
                    'location': location,
                    'phone': phone
                })
        
        return queries[:3]  # Limit to top 3 variations
    
    async def _mine_business_directories(self, business_name: str, address: str, phone: str) -> Optional[str]:
        """
        Mine multiple business directories for contact information - COMPLETELY FREE
        """
        try:
            directories = self._get_business_directories()
            search_queries = self._generate_directory_search_queries(business_name, address, phone)
            
            logger.info(f"  → Mining {len(directories)} directories with {len(search_queries)} query variations")
            
            # Try high priority directories first
            high_priority = [d for d in directories if d.get('priority') == 'high']
            medium_priority = [d for d in directories if d.get('priority') == 'medium']
            low_priority = [d for d in directories if d.get('priority') == 'low']
            
            ordered_directories = high_priority + medium_priority + low_priority
            
            for directory in ordered_directories:
                for query in search_queries:
                    try:
                        logger.debug(f"  → Searching {directory['name']} for: {query['business']}")
                        
                        email = await self._search_directory(directory, query, business_name)
                        if email:
                            logger.info(f"  ✅ Found email in {directory['name']}: {email}")
                            return email
                            
                    except Exception as e:
                        logger.debug(f"  ⚠️ {directory['name']} search failed: {e}")
                        continue
                
                # Small delay between directories to be respectful
                await asyncio.sleep(1.0)
            
            logger.debug(f"No email found in business directories for {business_name}")
            return None
            
        except Exception as e:
            logger.debug(f"Error in business directory mining: {e}")
            return None
    
    async def _search_directory(self, directory: Dict[str, Any], query: Dict[str, str], business_name: str) -> Optional[str]:
        """
        Search a specific business directory for contact information
        """
        try:
            # Format the directory URL with search parameters
            search_url = directory['url'].format(
                business=query['business'].replace(' ', '+'),
                location=query['location'].replace(' ', '+').replace(',', '%2C')
            )
            
            logger.debug(f"    → Directory URL: {search_url[:80]}...")
            
            async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5',
                    'Accept-Encoding': 'gzip, deflate',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1'
                }
                
                response = await client.get(search_url, headers=headers)
                
                if response.status_code == 200:
                    # Extract emails from the directory page
                    emails = self._extract_emails_from_directory_page(
                        response.text, 
                        directory['email_selectors'],
                        business_name
                    )
                    
                    if emails:
                        # Validate and return first business-related email
                        for email in emails:
                            if self._is_business_related_email(email, business_name):
                                return email
                else:
                    logger.debug(f"    ⚠️ {directory['name']} returned status {response.status_code}")
                    
        except Exception as e:
            logger.debug(f"    ⚠️ Error searching {directory['name']}: {e}")
        
        return None
    
    def _extract_emails_from_directory_page(self, html_content: str, email_selectors: List[str], business_name: str) -> List[str]:
        """
        Extract emails from directory page HTML using multiple selectors
        """
        emails = set()
        
        try:
            # First, try to extract emails using regex (most reliable)
            text_emails = self.email_validator.extract_emails_from_text(html_content)
            emails.update(text_emails)
            
            # Then try CSS selectors if we have BeautifulSoup-like parsing
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(html_content, 'html.parser')
                
                for selector in email_selectors:
                    try:
                        elements = soup.select(selector)
                        for element in elements:
                            # Extract email from href attribute
                            if element.get('href', '').startswith('mailto:'):
                                email = element['href'].replace('mailto:', '').split('?')[0]
                                emails.add(email)
                            # Extract email from text content
                            elif element.text:
                                element_emails = self.email_validator.extract_emails_from_text(element.text)
                                emails.update(element_emails)
                    except Exception as e:
                        logger.debug(f"Selector {selector} failed: {e}")
                        continue
                        
            except ImportError:
                # BeautifulSoup not available, rely on regex extraction
                logger.debug("BeautifulSoup not available, using regex extraction only")
            
            # Filter and validate emails
            valid_emails = []
            for email in emails:
                if email and '@' in email:
                    validation = self.email_validator.validate_email_syntax(email)
                    if validation['valid']:
                        valid_emails.append(validation['email'])
            
            logger.debug(f"    → Extracted {len(valid_emails)} valid emails from directory page")
            return valid_emails[:5]  # Return top 5 emails
            
        except Exception as e:
            logger.debug(f"Error extracting emails from directory page: {e}")
            return []
    
    def _get_social_media_platforms(self) -> List[Dict[str, Any]]:
        """
        Get list of social media platforms to mine - COMPLETELY FREE
        """
        return [
            {
                'name': 'Facebook',
                'search_url': 'https://www.facebook.com/search/pages/?q={business}+{location}',
                'profile_indicators': ['/pages/', 'facebook.com/', '/business/'],
                'email_selectors': ['.contact-info', '.about-section', '.page-info'],
                'contact_patterns': ['Contact', 'Email', 'Get in touch', 'Reach us'],
                'priority': 'high'
            },
            {
                'name': 'LinkedIn',
                'search_url': 'https://www.linkedin.com/search/results/companies/?keywords={business}+{location}',
                'profile_indicators': ['/company/', 'linkedin.com/in/', '/business/'],
                'email_selectors': ['.contact-info', '.company-details', '.about-section'],
                'contact_patterns': ['Contact', 'Email', 'Website', 'Get in touch'],
                'priority': 'high'
            },
            {
                'name': 'Instagram',
                'search_url': 'https://www.instagram.com/explore/tags/{business_hashtag}/',
                'profile_indicators': ['instagram.com/', '/business/', '/company/'],
                'email_selectors': ['.bio', '.contact-info', '.profile-info'],
                'contact_patterns': ['Email', 'Contact', 'DM', 'Business inquiries'],
                'priority': 'medium'
            },
            {
                'name': 'Twitter',
                'search_url': 'https://twitter.com/search?q={business}+{location}',
                'profile_indicators': ['twitter.com/', '/business/', '/company/'],
                'email_selectors': ['.profile-bio', '.contact-info', '.business-info'],
                'contact_patterns': ['Email', 'Contact', 'DM', 'Business'],
                'priority': 'medium'
            },
            {
                'name': 'YouTube',
                'search_url': 'https://www.youtube.com/results?search_query={business}+{location}',
                'profile_indicators': ['youtube.com/channel/', 'youtube.com/c/', 'youtube.com/@'],
                'email_selectors': ['.about-section', '.channel-info', '.business-email'],
                'contact_patterns': ['Business inquiries', 'Contact', 'Email'],
                'priority': 'low'
            }
        ]
    
    def _generate_social_search_queries(self, business_name: str, address: str, phone: str) -> List[Dict[str, str]]:
        """
        Generate search queries for social media platforms
        """
        location = self._clean_location_for_search(address)
        
        # Clean business name for social media search
        clean_business = business_name.strip()
        
        # Generate hashtag version (remove spaces and special chars)
        hashtag_business = clean_business.lower().replace(' ', '').replace('&', 'and')
        hashtag_business = ''.join(c for c in hashtag_business if c.isalnum())
        
        # Generate search variations
        business_variations = [
            clean_business,
            clean_business.replace('&', 'and'),
            clean_business.replace(' LLC', '').replace(' Inc', '').replace(' Corp', ''),
            clean_business.split()[0] if ' ' in clean_business else clean_business  # First word
        ]
        
        queries = []
        for business in business_variations:
            if business:
                queries.append({
                    'business': business,
                    'business_hashtag': hashtag_business,
                    'location': location,
                    'phone': phone
                })
        
        return queries[:3]  # Limit to top 3 variations
    
    async def _mine_social_media(self, business_name: str, address: str, phone: str) -> Optional[str]:
        """
        Mine social media platforms for business contact information - COMPLETELY FREE
        """
        try:
            platforms = self._get_social_media_platforms()
            search_queries = self._generate_social_search_queries(business_name, address, phone)
            
            logger.info(f"  → Mining {len(platforms)} social platforms with {len(search_queries)} query variations")
            
            # Try high priority platforms first
            high_priority = [p for p in platforms if p.get('priority') == 'high']
            medium_priority = [p for p in platforms if p.get('priority') == 'medium']
            low_priority = [p for p in platforms if p.get('priority') == 'low']
            
            ordered_platforms = high_priority + medium_priority + low_priority
            
            for platform in ordered_platforms:
                for query in search_queries:
                    try:
                        logger.debug(f"  → Searching {platform['name']} for: {query['business']}")
                        
                        email = await self._search_social_platform(platform, query, business_name)
                        if email:
                            logger.info(f"  ✅ Found email on {platform['name']}: {email}")
                            return email
                            
                    except Exception as e:
                        logger.debug(f"  ⚠️ {platform['name']} search failed: {e}")
                        continue
                
                # Small delay between platforms to be respectful
                await asyncio.sleep(1.5)
            
            logger.debug(f"No email found on social media for {business_name}")
            return None
            
        except Exception as e:
            logger.debug(f"Error in social media mining: {e}")
            return None
    
    async def _search_social_platform(self, platform: Dict[str, Any], query: Dict[str, str], business_name: str) -> Optional[str]:
        """
        Search a specific social media platform for business contact information
        """
        try:
            # Format the platform URL with search parameters
            search_url = platform['search_url'].format(
                business=query['business'].replace(' ', '+'),
                business_hashtag=query['business_hashtag'],
                location=query['location'].replace(' ', '+').replace(',', '%2C')
            )
            
            logger.debug(f"    → {platform['name']} URL: {search_url[:80]}...")
            
            async with httpx.AsyncClient(timeout=25.0, follow_redirects=True) as client:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5',
                    'Accept-Encoding': 'gzip, deflate',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                    'Sec-Fetch-Dest': 'document',
                    'Sec-Fetch-Mode': 'navigate',
                    'Sec-Fetch-Site': 'none'
                }
                
                response = await client.get(search_url, headers=headers)
                
                if response.status_code == 200:
                    # Extract business profiles from search results
                    profiles = self._extract_business_profiles_from_social(
                        response.text,
                        platform,
                        business_name
                    )
                    
                    # Search each profile for contact information
                    for profile_url in profiles[:3]:  # Check top 3 profiles
                        try:
                            email = await self._extract_contact_from_social_profile(
                                profile_url,
                                platform,
                                business_name,
                                client
                            )
                            if email:
                                return email
                        except Exception as e:
                            logger.debug(f"    ⚠️ Error checking profile {profile_url}: {e}")
                            continue
                            
                else:
                    logger.debug(f"    ⚠️ {platform['name']} returned status {response.status_code}")
                    
        except Exception as e:
            logger.debug(f"    ⚠️ Error searching {platform['name']}: {e}")
        
        return None
    
    def _extract_business_profiles_from_social(self, html_content: str, platform: Dict[str, Any], business_name: str) -> List[str]:
        """
        Extract business profile URLs from social media search results
        """
        profiles = set()
        
        try:
            import re
            
            # Platform-specific URL patterns
            url_patterns = {
                'Facebook': [
                    r'href="(https://www\.facebook\.com/[^"]+)"',
                    r'href="(/[^"]*pages[^"]+)"',
                    r'(facebook\.com/[^\s<>"]+)'
                ],
                'LinkedIn': [
                    r'href="(https://www\.linkedin\.com/company/[^"]+)"',
                    r'href="(/company/[^"]+)"',
                    r'(linkedin\.com/company/[^\s<>"]+)'
                ],
                'Instagram': [
                    r'href="(https://www\.instagram\.com/[^"]+)"',
                    r'href="(/[^"]*[^"]+)"',
                    r'(instagram\.com/[^\s<>"]+)'
                ],
                'Twitter': [
                    r'href="(https://twitter\.com/[^"]+)"',
                    r'href="(/[^"]+)"',
                    r'(twitter\.com/[^\s<>"]+)'
                ],
                'YouTube': [
                    r'href="(https://www\.youtube\.com/channel/[^"]+)"',
                    r'href="(https://www\.youtube\.com/c/[^"]+)"',
                    r'href="(https://www\.youtube\.com/@[^"]+)"'
                ]
            }
            
            patterns = url_patterns.get(platform['name'], [])
            
            for pattern in patterns:
                matches = re.findall(pattern, html_content, re.IGNORECASE)
                for match in matches:
                    url = match.strip()
                    
                    # Clean up URL
                    if url.startswith('/'):
                        if platform['name'] == 'Facebook':
                            url = 'https://www.facebook.com' + url
                        elif platform['name'] == 'LinkedIn':
                            url = 'https://www.linkedin.com' + url
                        elif platform['name'] == 'Instagram':
                            url = 'https://www.instagram.com' + url
                        elif platform['name'] == 'Twitter':
                            url = 'https://twitter.com' + url
                    
                    # Validate URL contains business-related terms
                    if self._is_business_related_social_profile(url, business_name):
                        profiles.add(url)
            
            logger.debug(f"    → Found {len(profiles)} potential business profiles on {platform['name']}")
            return list(profiles)[:5]  # Return top 5 profiles
            
        except Exception as e:
            logger.debug(f"Error extracting profiles from {platform['name']}: {e}")
            return []
    
    def _is_business_related_social_profile(self, profile_url: str, business_name: str) -> bool:
        """
        Check if a social media profile URL is likely related to the business
        """
        try:
            profile_url_lower = profile_url.lower()
            business_name_lower = business_name.lower()
            
            # Clean business name for comparison
            clean_business = business_name_lower.replace(' ', '').replace('-', '').replace('&', 'and')
            business_words = clean_business.split()
            
            # Check if any significant business word is in the profile URL
            for word in business_words:
                if len(word) > 3 and word in profile_url_lower:
                    return True
            
            # Check for common business indicators in URL
            business_indicators = ['business', 'company', 'corp', 'inc', 'llc', 'official']
            if any(indicator in profile_url_lower for indicator in business_indicators):
                return True
            
            return False
            
        except Exception as e:
            logger.debug(f"Error validating social profile {profile_url}: {e}")
            return True  # Default to accepting if we can't determine
    
    async def _extract_contact_from_social_profile(self, profile_url: str, platform: Dict[str, Any], business_name: str, client: httpx.AsyncClient) -> Optional[str]:
        """
        Extract contact information from a specific social media profile
        """
        try:
            logger.debug(f"    → Checking profile: {profile_url[:60]}...")
            
            response = await client.get(profile_url, timeout=20.0)
            
            if response.status_code == 200:
                # Extract emails from profile page
                emails = self._extract_emails_from_social_profile_page(
                    response.text,
                    platform['email_selectors'],
                    platform['contact_patterns'],
                    business_name
                )
                
                if emails:
                    # Return first business-related email
                    for email in emails:
                        if self._is_business_related_email(email, business_name):
                            return email
            else:
                logger.debug(f"    ⚠️ Profile returned status {response.status_code}")
                
        except Exception as e:
            logger.debug(f"    ⚠️ Error extracting from profile: {e}")
        
        return None
    
    async def _mine_whois_dns_records(self, business_name: str, website: str) -> Optional[str]:
        """
        Mine WHOIS, DNS and SSL certificate records for domain owner emails - COMPLETELY FREE
        Using the WhoisDnsMiner module for implementation
        """
        return await self.whois_dns_miner.mine_records(business_name, website)
    
    def _extract_emails_from_social_profile_page(self, html_content: str, email_selectors: List[str], contact_patterns: List[str], business_name: str) -> List[str]:
        """
        Extract emails from social media profile page HTML
        """
        emails = set()
        
        try:
            # First, extract emails using regex (most reliable)
            text_emails = self.email_validator.extract_emails_from_text(html_content)
            emails.update(text_emails)
            
            # Then try CSS selectors if available
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(html_content, 'html.parser')
                
                # Try email selectors
                for selector in email_selectors:
                    try:
                        elements = soup.select(selector)
                        for element in elements:
                            # Extract email from href attribute
                            if element.get('href', '').startswith('mailto:'):
                                email = element['href'].replace('mailto:', '').split('?')[0]
                                emails.add(email)
                            # Extract email from text content
                            elif element.text:
                                element_emails = self.email_validator.extract_emails_from_text(element.text)
                                emails.update(element_emails)
                    except Exception as e:
                        logger.debug(f"Selector {selector} failed: {e}")
                        continue
                
                # Look for contact patterns in text
                for pattern in contact_patterns:
                    try:
                        # Find elements containing contact patterns
                        contact_elements = soup.find_all(text=re.compile(pattern, re.IGNORECASE))
                        for element in contact_elements:
                            parent = element.parent if element.parent else element
                            parent_text = parent.get_text() if hasattr(parent, 'get_text') else str(parent)
                            pattern_emails = self.email_validator.extract_emails_from_text(parent_text)
                            emails.update(pattern_emails)
                    except Exception as e:
                        logger.debug(f"Contact pattern {pattern} failed: {e}")
                        continue
                        
            except ImportError:
                # BeautifulSoup not available, rely on regex extraction
                logger.debug("BeautifulSoup not available for social media parsing")
            
            # Filter and validate emails
            valid_emails = []
            for email in emails:
                if email and '@' in email:
                    validation = self.email_validator.validate_email_syntax(email)
                    if validation['valid']:
                        valid_emails.append(validation['email'])
            
            logger.debug(f"    → Extracted {len(valid_emails)} valid emails from social profile")
            return valid_emails[:3]  # Return top 3 emails
            
        except Exception as e:
            logger.debug(f"Error extracting emails from social profile: {e}")
            return []
    
    async def _search_business_email(self, business_name: str, address: str, phone: str) -> Optional[str]:
        """
        Legacy method - kept for backward compatibility
        Now calls the enhanced version
        """
        return await self._search_business_email_enhanced(business_name, address, phone)
    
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
        # Semaphore to limit concurrent operations
        self.email_finding_semaphore = asyncio.Semaphore(3)



# Singleton
_scraper = None


async def get_google_maps_playwright_scraper() -> GoogleMapsPlaywrightScraper:
    """Get or create Google Maps Playwright scraper instance"""
    global _scraper
    if _scraper is None:
        _scraper = GoogleMapsPlaywrightScraper()
        await _scraper.start_browser()
    return _scraper

    async def _check_memory_usage(self):
        # Monitor memory usage and take action if too high
        try:
            process = psutil.Process(os.getpid())
            memory_info = process.memory_info()
            memory_mb = memory_info.rss / (1024 * 1024)
            
            # If memory usage is above 80% of 1GB, take action
            if memory_mb > 820:
                logger.warning(f"Memory usage high: {memory_mb:.2f} MB. Performing cleanup.")
                gc.collect()
                
                # If still too high, restart browser
                memory_info = process.memory_info()
                memory_mb = memory_info.rss / (1024 * 1024)
                if memory_mb > 900:
                    logger.warning("Memory critical. Restarting browser.")
                    if self.browser:
                        await self._restart_browser()
            return memory_mb
        except Exception as e:
            logger.error(f"Error checking memory usage: {e}")
            return 0
    
    async def _restart_browser(self):
        # Restart the browser to reduce memory usage
        try:
            if self.browser:
                logger.info("Closing browser to free memory")
                await self.browser.close()
                self.browser = None
                
            # Force garbage collection
            gc.collect()
            
            # Restart browser
            logger.info("Restarting browser")
            await self._init_browser()
            logger.info("Browser restarted successfully")
        except Exception as e:
            logger.error(f"Error restarting browser: {e}")
