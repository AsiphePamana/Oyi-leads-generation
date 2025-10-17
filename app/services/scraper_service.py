"""
Centralized scraper service for lead generation
Handles scraping from multiple platforms: Google Maps, LinkedIn, Facebook
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import asyncio
import random
import re
from urllib.parse import quote_plus

from playwright.async_api import async_playwright, Browser, Page
from sqlalchemy.orm import Session
from app.models.lead import Lead
from app.models.scraping_job import ScrapingJob, JobStatus
from app.models.organization import Organization
from app.core.config import settings

logger = logging.getLogger(__name__)


class ScraperService:
    """
    Unified scraper service for all platforms
    """
    
    def __init__(self):
        self.supported_platforms = ["google_maps", "linkedin", "facebook"]
        self.rate_limits = {
            "google_maps": 100,  # requests per hour
            "linkedin": 50,
            "facebook": 30
        }
    
    async def scrape_google_maps(
        self,
        query: str,
        location: str,
        max_results: int = 50,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Scrape business data from Google Maps using Playwright
        
        Args:
            query: Search query (e.g., "restaurants", "dentists")
            location: Location to search (e.g., "New York, NY")
            max_results: Maximum number of results to return
            filters: Additional filters (rating, price_level, etc.)
        
        Returns:
            List of business data dictionaries
        """
        logger.info(f"Scraping Google Maps: query='{query}', location='{location}'")
        
        results = []
        
        try:
            async with async_playwright() as p:
                # Launch browser (headless for production)
                browser = await p.chromium.launch(
                    headless=True,
                    args=['--no-sandbox', '--disable-setuid-sandbox']
                )
                
                # Create context with random user agent
                context = await browser.new_context(
                    user_agent=self._get_random_user_agent(),
                    viewport={'width': 1920, 'height': 1080}
                )
                
                page = await context.new_page()
                
                # Build Google Maps search URL
                search_query = f"{query} {location}"
                encoded_query = quote_plus(search_query)
                url = f"https://www.google.com/maps/search/{encoded_query}"
                
                logger.info(f"Navigating to: {url}")
                await page.goto(url, wait_until='networkidle', timeout=30000)
                
                # Wait for results to load
                await page.wait_for_selector('div[role="feed"]', timeout=10000)
                await asyncio.sleep(2)  # Additional wait for dynamic content
                
                # Scroll to load more results
                results_container = await page.query_selector('div[role="feed"]')
                if results_container:
                    for _ in range(min(max_results // 10, 5)):  # Scroll 5 times max
                        await page.evaluate('document.querySelector(\'div[role="feed"]\').scrollBy(0, 1000)')
                        await asyncio.sleep(random.uniform(1, 2))
                
                # Extract business listings
                business_cards = await page.query_selector_all('div[role="article"]')
                logger.info(f"Found {len(business_cards)} business listings")
                
                for i, card in enumerate(business_cards[:max_results]):
                    if i >= max_results:
                        break
                    
                    try:
                        business_data = await self._extract_google_maps_business(page, card)
                        if business_data:
                            results.append(business_data)
                            logger.info(f"Extracted: {business_data.get('business_name', 'Unknown')}")
                        
                        # Random delay to avoid detection
                        await asyncio.sleep(random.uniform(0.5, 1.5))
                        
                    except Exception as e:
                        logger.error(f"Error extracting business {i}: {str(e)}")
                        continue
                
                await browser.close()
            
            logger.info(f"Google Maps scraping completed: {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Google Maps scraping error: {str(e)}")
            raise
    
    async def _extract_google_maps_business(self, page: Page, card) -> Optional[Dict[str, Any]]:
        """Extract business data from a Google Maps listing card"""
        try:
            business_data = {
                "source": "google_maps",
                "scraped_at": datetime.utcnow().isoformat()
            }
            
            # Click on the business to open details panel
            await card.click()
            await asyncio.sleep(random.uniform(1, 2))
            
            # Extract business name
            name_elem = await page.query_selector('h1.DUwDvf')
            if name_elem:
                business_data['business_name'] = await name_elem.inner_text()
            
            # Extract rating
            rating_elem = await page.query_selector('div.F7nice span[aria-label*="stars"]')
            if rating_elem:
                rating_text = await rating_elem.get_attribute('aria-label')
                rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                if rating_match:
                    business_data['rating'] = float(rating_match.group(1))
            
            # Extract reviews count
            reviews_elem = await page.query_selector('div.F7nice span[aria-label*="reviews"]')
            if reviews_elem:
                reviews_text = await reviews_elem.inner_text()
                reviews_match = re.search(r'(\d+)', reviews_text.replace(',', ''))
                if reviews_match:
                    business_data['reviews_count'] = int(reviews_match.group(1))
            
            # Extract category
            category_elem = await page.query_selector('button[jsaction*="category"]')
            if category_elem:
                business_data['category'] = await category_elem.inner_text()
            
            # Extract address
            address_elem = await page.query_selector('button[data-item-id="address"]')
            if address_elem:
                business_data['address'] = await address_elem.get_attribute('aria-label')
            
            # Extract phone
            phone_elem = await page.query_selector('button[data-item-id*="phone"]')
            if phone_elem:
                phone_text = await phone_elem.get_attribute('aria-label')
                phone_match = re.search(r'[\d\s\-\+\(\)]+', phone_text)
                if phone_match:
                    business_data['phone'] = phone_match.group().strip()
            
            # Extract website
            website_elem = await page.query_selector('a[data-item-id="authority"]')
            if website_elem:
                business_data['website'] = await website_elem.get_attribute('href')
            
            # Extract coordinates from URL
            url = page.url
            coords_match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', url)
            if coords_match:
                business_data['latitude'] = float(coords_match.group(1))
                business_data['longitude'] = float(coords_match.group(2))
            
            return business_data if business_data.get('business_name') else None
            
        except Exception as e:
            logger.error(f"Error extracting business data: {str(e)}")
            return None
    
    def _get_random_user_agent(self) -> str:
        """Get a random user agent to avoid detection"""
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
        ]
        return random.choice(user_agents)
    
    async def scrape_linkedin(
        self,
        industry: str,
        location: str,
        job_titles: List[str],
        max_results: int = 50,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Scrape professional profiles from LinkedIn using Playwright
        
        Args:
            industry: Target industry
            location: Location to search
            job_titles: List of job titles to search for
            max_results: Maximum number of results
            filters: Additional filters (company_size, etc.)
        
        Returns:
            List of profile data dictionaries
        """
        logger.info(f"Scraping LinkedIn: industry='{industry}', location='{location}'")
        
        results = []
        
        try:
            async with async_playwright() as p:
                # Launch browser
                browser = await p.chromium.launch(
                    headless=True,
                    args=['--no-sandbox', '--disable-setuid-sandbox']
                )
                
                context = await browser.new_context(
                    user_agent=self._get_random_user_agent(),
                    viewport={'width': 1920, 'height': 1080}
                )
                
                page = await context.new_page()
                
                # LinkedIn requires login - this is a simplified version
                # In production, you'd need to handle authentication properly
                
                for job_title in job_titles[:3]:  # Limit to 3 job titles
                    try:
                        # Build LinkedIn search URL
                        search_query = f"{job_title} {industry} {location}"
                        encoded_query = quote_plus(search_query)
                        url = f"https://www.linkedin.com/search/results/people/?keywords={encoded_query}"
                        
                        logger.info(f"Searching LinkedIn for: {search_query}")
                        await page.goto(url, wait_until='networkidle', timeout=30000)
                        
                        # Wait for results
                        await asyncio.sleep(3)
                        
                        # Extract profile cards
                        profile_cards = await page.query_selector_all('div.entity-result')
                        logger.info(f"Found {len(profile_cards)} LinkedIn profiles")
                        
                        for i, card in enumerate(profile_cards[:max_results]):
                            if len(results) >= max_results:
                                break
                            
                            try:
                                profile_data = await self._extract_linkedin_profile(page, card)
                                if profile_data:
                                    results.append(profile_data)
                                    logger.info(f"Extracted: {profile_data.get('full_name', 'Unknown')}")
                                
                                await asyncio.sleep(random.uniform(1, 2))
                                
                            except Exception as e:
                                logger.error(f"Error extracting LinkedIn profile {i}: {str(e)}")
                                continue
                        
                        if len(results) >= max_results:
                            break
                        
                        await asyncio.sleep(random.uniform(2, 4))
                        
                    except Exception as e:
                        logger.error(f"Error searching for {job_title}: {str(e)}")
                        continue
                
                await browser.close()
            
            logger.info(f"LinkedIn scraping completed: {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"LinkedIn scraping error: {str(e)}")
            raise
    
    async def _extract_linkedin_profile(self, page: Page, card) -> Optional[Dict[str, Any]]:
        """Extract profile data from a LinkedIn profile card"""
        try:
            profile_data = {
                "source": "linkedin",
                "scraped_at": datetime.utcnow().isoformat()
            }
            
            # Extract name
            name_elem = await card.query_selector('span.entity-result__title-text a span[aria-hidden="true"]')
            if name_elem:
                profile_data['full_name'] = await name_elem.inner_text()
            
            # Extract job title
            title_elem = await card.query_selector('div.entity-result__primary-subtitle')
            if title_elem:
                profile_data['job_title'] = await title_elem.inner_text()
            
            # Extract company
            company_elem = await card.query_selector('div.entity-result__secondary-subtitle')
            if company_elem:
                company_text = await company_elem.inner_text()
                profile_data['company'] = company_text.strip()
            
            # Extract location
            location_elem = await card.query_selector('div.entity-result__location')
            if location_elem:
                profile_data['location'] = await location_elem.inner_text()
            
            # Extract LinkedIn URL
            link_elem = await card.query_selector('a.app-aware-link')
            if link_elem:
                profile_data['linkedin_url'] = await link_elem.get_attribute('href')
            
            # Extract profile image (can be used for verification)
            img_elem = await card.query_selector('img.presence-entity__image')
            if img_elem:
                profile_data['profile_image_url'] = await img_elem.get_attribute('src')
            
            return profile_data if profile_data.get('full_name') else None
            
        except Exception as e:
            logger.error(f"Error extracting LinkedIn profile data: {str(e)}")
            return None
    
    async def scrape_facebook(
        self,
        category: str,
        location: str,
        max_results: int = 50,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Scrape business pages from Facebook
        
        Args:
            category: Business category
            location: Location to search
            max_results: Maximum number of results
            filters: Additional filters
        
        Returns:
            List of business page data dictionaries
        """
        logger.info(f"Scraping Facebook: category='{category}', location='{location}'")
        
        try:
            results = []
            
            # Example structure
            # results.append({
            #     "business_name": "Example Business",
            #     "category": "Local Business",
            #     "address": "123 Main St",
            #     "phone": "+1234567890",
            #     "website": "https://example.com",
            #     "facebook_url": "https://facebook.com/examplebusiness",
            #     "likes_count": 1000,
            #     "rating": 4.5,
            #     "source": "facebook"
            # })
            
            logger.info(f"Facebook scraping completed: {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Facebook scraping error: {str(e)}")
            raise
    
    async def scrape_platform(
        self,
        platform: str,
        params: Dict[str, Any],
        db: Session,
        user_id: int,
        organization_id: int
    ) -> Dict[str, Any]:
        """
        Universal scraping method that routes to the appropriate platform scraper
        
        Args:
            platform: Platform name ('google_maps', 'linkedin', 'facebook')
            params: Platform-specific parameters
            db: Database session
            user_id: User ID
            organization_id: Organization ID
        
        Returns:
            Scraping results with metadata
        """
        if platform not in self.supported_platforms:
            raise ValueError(f"Unsupported platform: {platform}")
        
        # Create scraping job record
        job = ScrapingJob(
            user_id=user_id,
            organization_id=organization_id,
            platform=platform,
            status=JobStatus.RUNNING,
            parameters=params,
            started_at=datetime.utcnow()
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        
        try:
            # Route to appropriate scraper
            if platform == "google_maps":
                results = await self.scrape_google_maps(
                    query=params.get("query", ""),
                    location=params.get("location", ""),
                    max_results=params.get("max_results", 50),
                    filters=params.get("filters")
                )
            elif platform == "linkedin":
                results = await self.scrape_linkedin(
                    industry=params.get("industry", ""),
                    location=params.get("location", ""),
                    job_titles=params.get("job_titles", []),
                    max_results=params.get("max_results", 50),
                    filters=params.get("filters")
                )
            elif platform == "facebook":
                results = await self.scrape_facebook(
                    category=params.get("category", ""),
                    location=params.get("location", ""),
                    max_results=params.get("max_results", 50),
                    filters=params.get("filters")
                )
            else:
                results = []
            
            # Update job status
            job.status = JobStatus.COMPLETED
            job.completed_at = datetime.utcnow()
            job.results_count = len(results)
            db.commit()
            
            return {
                "success": True,
                "job_id": job.id,
                "platform": platform,
                "results_count": len(results),
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Scraping error for {platform}: {str(e)}")
            
            # Update job with error
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.utcnow()
            db.commit()
            
            return {
                "success": False,
                "job_id": job.id,
                "platform": platform,
                "error": str(e)
            }
    
    async def enrich_lead_data(
        self,
        lead_data: Dict[str, Any],
        enrichment_services: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Enrich lead data with additional information
        
        Args:
            lead_data: Basic lead data
            enrichment_services: List of enrichment services to use
                                (e.g., ['email_finder', 'phone_validator'])
        
        Returns:
            Enriched lead data
        """
        enriched_data = lead_data.copy()
        
        if not enrichment_services:
            enrichment_services = ['email_finder', 'company_info']
        
        try:
            # Email enrichment (Hunter.io, Snov.io, etc.)
            if 'email_finder' in enrichment_services and not enriched_data.get('email'):
                # Would integrate with email finding API
                pass
            
            # Phone validation
            if 'phone_validator' in enrichment_services and enriched_data.get('phone'):
                # Would integrate with phone validation API
                pass
            
            # Company information enrichment
            if 'company_info' in enrichment_services:
                # Would integrate with company data API (Clearbit, etc.)
                pass
            
            return enriched_data
            
        except Exception as e:
            logger.error(f"Lead enrichment error: {str(e)}")
            return enriched_data
    
    def validate_quota(
        self,
        db: Session,
        user_id: int,
        organization_id: int,
        requested_count: int
    ) -> Dict[str, Any]:
        """
        Validate if user has enough quota for scraping
        
        Args:
            db: Database session
            user_id: User ID
            organization_id: Organization ID
            requested_count: Number of leads requested
        
        Returns:
            Validation result with quota information
        """
        # Get organization's package limits
        org = db.query(Organization).filter(Organization.id == organization_id).first()
        
        if not org:
            return {
                "valid": False,
                "error": "Organization not found"
            }
        
        # Check quota (this would check against package limits)
        # For now, return structure
        return {
            "valid": True,
            "quota_remaining": 1000,  # Would be calculated from package
            "requested": requested_count,
            "allowed": True
        }
    
    async def save_leads_to_database(
        self,
        leads_data: List[Dict[str, Any]],
        db: Session,
        user_id: int,
        organization_id: int,
        source: str
    ) -> Dict[str, Any]:
        """
        Save scraped leads to database
        
        Args:
            leads_data: List of lead data dictionaries
            db: Database session
            user_id: User ID
            organization_id: Organization ID
            source: Source platform
        
        Returns:
            Save results with counts
        """
        saved_count = 0
        skipped_count = 0
        errors = []
        
        for lead_data in leads_data:
            try:
                # Check for duplicates
                existing = db.query(Lead).filter(
                    Lead.email == lead_data.get('email'),
                    Lead.organization_id == organization_id
                ).first()
                
                if existing:
                    skipped_count += 1
                    continue
                
                # Create new lead
                lead = Lead(
                    organization_id=organization_id,
                    created_by=user_id,
                    source=source,
                    **lead_data
                )
                db.add(lead)
                saved_count += 1
                
            except Exception as e:
                errors.append(f"Error saving lead: {str(e)}")
                logger.error(f"Error saving lead: {str(e)}")
        
        try:
            db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"Database commit error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
        
        return {
            "success": True,
            "saved": saved_count,
            "skipped": skipped_count,
            "total": len(leads_data),
            "errors": errors
        }


# Singleton instance
scraper_service = ScraperService()
