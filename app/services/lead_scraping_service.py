import asyncio
import aiohttp
import json
import logging
import re
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timezone, timedelta
from urllib.parse import urljoin, urlparse
import time
import random

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from app.core.config import settings
from app.services.ai_service import ai_service
from app.services.rate_limit_service import rate_limit_service
from app.models.scraping_job import ScrapingJob, ScrapedLead, ScrapingSource, ScrapingStatus, ScrapingQuota
from app.models.lead import Lead
from sqlalchemy.orm import Session

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LeadScrapingService:
    """Service for intelligent lead scraping with AI enhancement"""
    
    def __init__(self):
        self.session = None
        self.driver = None
        self.google_maps_api_key = settings.GOOGLE_MAPS_API_KEY
        self.linkedin_api_key = settings.LINKEDIN_API_KEY
        self.facebook_api_key = settings.FACEBOOK_API_KEY
        
        # Rate limiting
        self.default_delay = 2.0  # seconds between requests
        self.max_retries = 3
        
        # User agents for rotation
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        ]
    
    async def start_scraping_job(
        self,
        job_id: int,
        db: Session
    ) -> Dict[str, Any]:
        """Start a scraping job"""
        
        try:
            # Get job details
            job = db.query(ScrapingJob).filter(ScrapingJob.id == job_id).first()
            if not job:
                return {"success": False, "error": "Job not found"}
            
            # Check quota
            quota_check = self.check_scraping_quota(job.user_id, job.organization_id, db)
            if not quota_check["allowed"]:
                return {"success": False, "error": quota_check["reason"]}
            
            # Mark job as started
            job.mark_started()
            db.commit()
            
            # Route to appropriate scraper
            if job.source == ScrapingSource.GOOGLE_MAPS:
                result = await self.scrape_google_maps(job, db)
            elif job.source == ScrapingSource.LINKEDIN:
                result = await self.scrape_linkedin(job, db)
            elif job.source == ScrapingSource.FACEBOOK:
                result = await self.scrape_facebook(job, db)
            else:
                result = {"success": False, "error": f"Unsupported source: {job.source}"}
            
            # Update job status
            if result["success"]:
                job.mark_completed()
                job.total_scraped = result.get("total_scraped", 0)
                job.total_leads_created = result.get("total_leads_created", 0)
            else:
                job.mark_failed(result.get("error", "Unknown error"))
            
            db.commit()
            return result
            
        except Exception as e:
            logger.error(f"Error in scraping job {job_id}: {str(e)}")
            if job:
                job.mark_failed(str(e))
                db.commit()
            return {"success": False, "error": str(e)}
    
    async def scrape_google_maps(
        self,
        job: ScrapingJob,
        db: Session
    ) -> Dict[str, Any]:
        """Scrape leads from Google Maps"""
        
        try:
            scraped_leads = []
            
            if self.google_maps_api_key:
                # Use Google Places API
                results = await self.scrape_google_places_api(job)
            else:
                # Use web scraping
                results = await self.scrape_google_maps_web(job)
            
            # Process each result
            for i, raw_data in enumerate(results):
                try:
                    # Create scraped lead record
                    scraped_lead = ScrapedLead(
                        scraping_job_id=job.id,
                        raw_data=raw_data,
                        company_name=raw_data.get("name"),
                        email=raw_data.get("email"),
                        phone=raw_data.get("phone"),
                        website=raw_data.get("website"),
                        address=raw_data.get("address"),
                        city=raw_data.get("city"),
                        industry=raw_data.get("industry"),
                        scraping_source=ScrapingSource.GOOGLE_MAPS,
                        source_url=raw_data.get("url")
                    )
                    
                    # Calculate data completeness
                    scraped_lead.calculate_completeness()
                    
                    # AI enhancement if enabled
                    if job.ai_enhancement_enabled:
                        await self.enhance_lead_with_ai(scraped_lead, job.user_id)
                    
                    db.add(scraped_lead)
                    scraped_leads.append(scraped_lead)
                    
                    # Update progress
                    job.update_progress(i + 1, len(results))
                    if i % 10 == 0:  # Commit every 10 records
                        db.commit()
                    
                    # Rate limiting
                    await asyncio.sleep(job.delay_between_requests)
                    
                except Exception as e:
                    logger.error(f"Error processing Google Maps result: {str(e)}")
                    continue
            
            db.commit()
            
            # Process scraped leads into actual leads
            leads_created = await self.process_scraped_leads(scraped_leads, job, db)
            
            return {
                "success": True,
                "total_scraped": len(scraped_leads),
                "total_leads_created": leads_created,
                "source": "google_maps"
            }
            
        except Exception as e:
            logger.error(f"Error scraping Google Maps: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def scrape_google_places_api(self, job: ScrapingJob) -> List[Dict[str, Any]]:
        """Scrape using Google Places API"""
        
        results = []
        
        try:
            async with aiohttp.ClientSession() as session:
                # Text search
                search_url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
                params = {
                    "query": f"{job.search_query} {job.location or ''}",
                    "key": self.google_maps_api_key,
                    "type": "establishment"
                }
                
                next_page_token = None
                page_count = 0
                max_pages = 3  # Google allows up to 60 results (3 pages of 20)
                
                while page_count < max_pages:
                    if next_page_token:
                        params["pagetoken"] = next_page_token
                    
                    async with session.get(search_url, params=params) as response:
                        data = await response.json()
                        
                        if data.get("status") != "OK":
                            break
                        
                        # Process results
                        for place in data.get("results", []):
                            place_details = await self.get_place_details(session, place["place_id"])
                            if place_details:
                                results.append(place_details)
                        
                        # Check for next page
                        next_page_token = data.get("next_page_token")
                        if not next_page_token:
                            break
                        
                        page_count += 1
                        await asyncio.sleep(2)  # Required delay for next page token
                
        except Exception as e:
            logger.error(f"Error with Google Places API: {str(e)}")
        
        return results
    
    async def get_place_details(self, session: aiohttp.ClientSession, place_id: str) -> Dict[str, Any]:
        """Get detailed information for a place"""
        
        try:
            details_url = "https://maps.googleapis.com/maps/api/place/details/json"
            params = {
                "place_id": place_id,
                "key": self.google_maps_api_key,
                "fields": "name,formatted_address,formatted_phone_number,website,business_status,types,geometry,opening_hours,rating,user_ratings_total"
            }
            
            async with session.get(details_url, params=params) as response:
                data = await response.json()
                
                if data.get("status") == "OK":
                    result = data["result"]
                    
                    return {
                        "name": result.get("name"),
                        "address": result.get("formatted_address"),
                        "phone": result.get("formatted_phone_number"),
                        "website": result.get("website"),
                        "business_status": result.get("business_status"),
                        "types": result.get("types", []),
                        "rating": result.get("rating"),
                        "total_ratings": result.get("user_ratings_total"),
                        "place_id": place_id,
                        "url": f"https://maps.google.com/maps/place/?q=place_id:{place_id}"
                    }
        
        except Exception as e:
            logger.error(f"Error getting place details: {str(e)}")
        
        return None
    
    async def scrape_google_maps_web(self, job: ScrapingJob) -> List[Dict[str, Any]]:
        """Scrape Google Maps using web scraping"""
        
        results = []
        
        try:
            # Setup Chrome driver
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument(f"--user-agent={random.choice(self.user_agents)}")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            
            # Search on Google Maps
            search_query = f"{job.search_query} {job.location or ''}".strip()
            search_url = f"https://www.google.com/maps/search/{search_query.replace(' ', '+')}"
            
            self.driver.get(search_url)
            await asyncio.sleep(3)
            
            # Scroll to load more results
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            scroll_count = 0
            max_scrolls = 10
            
            while scroll_count < max_scrolls:
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                await asyncio.sleep(2)
                
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                
                last_height = new_height
                scroll_count += 1
            
            # Extract business listings
            listings = self.driver.find_elements(By.CSS_SELECTOR, "[data-result-index]")
            
            for listing in listings[:50]:  # Limit to 50 results
                try:
                    business_data = self.extract_google_maps_business_data(listing)
                    if business_data:
                        results.append(business_data)
                except Exception as e:
                    logger.error(f"Error extracting business data: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error in Google Maps web scraping: {str(e)}")
        
        finally:
            if self.driver:
                self.driver.quit()
        
        return results
    
    def extract_google_maps_business_data(self, listing) -> Dict[str, Any]:
        """Extract business data from Google Maps listing"""
        
        try:
            # Click on listing to get details
            listing.click()
            time.sleep(2)
            
            # Extract basic info
            name = self.safe_find_element_text(listing, "[data-value='Name']")
            address = self.safe_find_element_text(listing, "[data-value='Address']")
            phone = self.safe_find_element_text(listing, "[data-value='Phone']")
            website = self.safe_find_element_attribute(listing, "a[data-value='Website']", "href")
            
            # Extract additional info from sidebar
            rating = self.safe_find_element_text(self.driver, ".F7nice span[aria-hidden='true']")
            category = self.safe_find_element_text(self.driver, ".DkEaL")
            
            return {
                "name": name,
                "address": address,
                "phone": phone,
                "website": website,
                "rating": rating,
                "category": category,
                "url": self.driver.current_url
            }
            
        except Exception as e:
            logger.error(f"Error extracting business data: {str(e)}")
            return None
    
    async def scrape_linkedin(self, job: ScrapingJob, db: Session) -> Dict[str, Any]:
        """Scrape leads from LinkedIn"""
        
        try:
            # Note: LinkedIn scraping requires careful handling due to their ToS
            # This is a simplified implementation for demonstration
            
            results = []
            
            if self.linkedin_api_key:
                # Use LinkedIn API if available
                results = await self.scrape_linkedin_api(job)
            else:
                # Web scraping approach (use with caution)
                results = await self.scrape_linkedin_web(job)
            
            scraped_leads = []
            
            for i, raw_data in enumerate(results):
                try:
                    scraped_lead = ScrapedLead(
                        scraping_job_id=job.id,
                        raw_data=raw_data,
                        contact_name=raw_data.get("name"),
                        email=raw_data.get("email"),
                        company_name=raw_data.get("company"),
                        linkedin_url=raw_data.get("profile_url"),
                        industry=raw_data.get("industry"),
                        scraping_source=ScrapingSource.LINKEDIN,
                        source_url=raw_data.get("profile_url")
                    )
                    
                    scraped_lead.calculate_completeness()
                    
                    if job.ai_enhancement_enabled:
                        await self.enhance_lead_with_ai(scraped_lead, job.user_id)
                    
                    db.add(scraped_lead)
                    scraped_leads.append(scraped_lead)
                    
                    job.update_progress(i + 1, len(results))
                    if i % 10 == 0:
                        db.commit()
                    
                    await asyncio.sleep(job.delay_between_requests)
                    
                except Exception as e:
                    logger.error(f"Error processing LinkedIn result: {str(e)}")
                    continue
            
            db.commit()
            
            leads_created = await self.process_scraped_leads(scraped_leads, job, db)
            
            return {
                "success": True,
                "total_scraped": len(scraped_leads),
                "total_leads_created": leads_created,
                "source": "linkedin"
            }
            
        except Exception as e:
            logger.error(f"Error scraping LinkedIn: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def scrape_facebook(self, job: ScrapingJob, db: Session) -> Dict[str, Any]:
        """Scrape leads from Facebook"""
        
        try:
            # Facebook business page scraping
            results = []
            
            # Implementation would go here
            # Note: Facebook has strict policies about scraping
            
            return {
                "success": True,
                "total_scraped": 0,
                "total_leads_created": 0,
                "source": "facebook",
                "message": "Facebook scraping not implemented yet"
            }
            
        except Exception as e:
            logger.error(f"Error scraping Facebook: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def enhance_lead_with_ai(self, scraped_lead: ScrapedLead, user_id: int):
        """Enhance scraped lead data using AI"""
        
        try:
            if not ai_service.is_available():
                return
            
            # Prepare lead data for AI enhancement
            lead_data = {
                "company_name": scraped_lead.company_name,
                "contact_name": scraped_lead.contact_name,
                "email": scraped_lead.email,
                "phone": scraped_lead.phone,
                "website": scraped_lead.website,
                "address": scraped_lead.address,
                "industry": scraped_lead.industry,
                "raw_data": scraped_lead.raw_data
            }
            
            # AI enhancement prompt
            enhancement_result = await ai_service.enhance_lead_data(lead_data, user_id)
            
            if enhancement_result.get("success"):
                # Update scraped lead with AI enhancements
                enhanced_data = enhancement_result.get("enhanced_data", {})
                
                scraped_lead.ai_processed = True
                scraped_lead.ai_validation_score = enhancement_result.get("validation_score", 0)
                scraped_lead.ai_quality_score = enhancement_result.get("quality_score", 0)
                scraped_lead.ai_enrichment_data = enhanced_data
                
                # Update fields with AI-enhanced data
                if enhanced_data.get("email") and not scraped_lead.email:
                    scraped_lead.email = enhanced_data["email"]
                
                if enhanced_data.get("industry") and not scraped_lead.industry:
                    scraped_lead.industry = enhanced_data["industry"]
                
                if enhanced_data.get("employee_count"):
                    scraped_lead.employee_count = enhanced_data["employee_count"]
                
                # Recalculate completeness after enhancement
                scraped_lead.calculate_completeness()
            
        except Exception as e:
            logger.error(f"Error enhancing lead with AI: {str(e)}")
    
    async def process_scraped_leads(
        self,
        scraped_leads: List[ScrapedLead],
        job: ScrapingJob,
        db: Session
    ) -> int:
        """Process scraped leads into actual Lead records"""
        
        leads_created = 0
        
        try:
            for scraped_lead in scraped_leads:
                # Check for duplicates
                existing_lead = self.find_duplicate_lead(scraped_lead, db)
                
                if existing_lead:
                    scraped_lead.mark_duplicate(existing_lead.id)
                    continue
                
                # Create new lead
                lead_data = {
                    "first_name": self.extract_first_name(scraped_lead.contact_name),
                    "last_name": self.extract_last_name(scraped_lead.contact_name),
                    "email": scraped_lead.email,
                    "phone": scraped_lead.phone,
                    "company": scraped_lead.company_name,
                    "website": scraped_lead.website,
                    "industry": scraped_lead.industry,
                    "address": scraped_lead.address,
                    "city": scraped_lead.city,
                    "state": scraped_lead.state,
                    "country": scraped_lead.country,
                    "postal_code": scraped_lead.postal_code,
                    "linkedin_url": scraped_lead.linkedin_url,
                    "facebook_url": scraped_lead.facebook_url,
                    "source": f"Scraped from {scraped_lead.scraping_source}",
                    "organization_id": job.organization_id,
                    "created_by_user_id": job.user_id
                }
                
                # Create lead
                new_lead = Lead(**lead_data)
                db.add(new_lead)
                db.flush()  # Get the ID
                
                # Mark scraped lead as processed
                scraped_lead.mark_processed(new_lead.id)
                
                leads_created += 1
            
            db.commit()
            
        except Exception as e:
            logger.error(f"Error processing scraped leads: {str(e)}")
            db.rollback()
        
        return leads_created
    
    def find_duplicate_lead(self, scraped_lead: ScrapedLead, db: Session) -> Optional[Lead]:
        """Find duplicate lead in database"""
        
        # Check by email first
        if scraped_lead.email:
            existing = db.query(Lead).filter(
                Lead.email == scraped_lead.email,
                Lead.organization_id == scraped_lead.scraping_job.organization_id
            ).first()
            if existing:
                return existing
        
        # Check by company and phone
        if scraped_lead.company_name and scraped_lead.phone:
            existing = db.query(Lead).filter(
                Lead.company == scraped_lead.company_name,
                Lead.phone == scraped_lead.phone,
                Lead.organization_id == scraped_lead.scraping_job.organization_id
            ).first()
            if existing:
                return existing
        
        return None
    
    def extract_first_name(self, full_name: str) -> str:
        """Extract first name from full name"""
        if not full_name:
            return ""
        parts = full_name.strip().split()
        return parts[0] if parts else ""
    
    def extract_last_name(self, full_name: str) -> str:
        """Extract last name from full name"""
        if not full_name:
            return ""
        parts = full_name.strip().split()
        return " ".join(parts[1:]) if len(parts) > 1 else ""
    
    def safe_find_element_text(self, parent, selector: str) -> str:
        """Safely find element text"""
        try:
            element = parent.find_element(By.CSS_SELECTOR, selector)
            return element.text.strip()
        except:
            return ""
    
    def safe_find_element_attribute(self, parent, selector: str, attribute: str) -> str:
        """Safely find element attribute"""
        try:
            element = parent.find_element(By.CSS_SELECTOR, selector)
            return element.get_attribute(attribute) or ""
        except:
            return ""
    
    def check_scraping_quota(
        self,
        user_id: int,
        organization_id: int,
        db: Session
    ) -> Dict[str, Any]:
        """Check if user has scraping quota available"""
        
        # Get or create quota record
        quota = db.query(ScrapingQuota).filter(
            ScrapingQuota.user_id == user_id,
            ScrapingQuota.organization_id == organization_id
        ).first()
        
        if not quota:
            # Create default quota
            quota = ScrapingQuota(
                user_id=user_id,
                organization_id=organization_id
            )
            db.add(quota)
            db.commit()
        
        # Check if quota allows scraping
        if not quota.can_scrape():
            return {
                "allowed": False,
                "reason": f"Quota exceeded. Monthly: {quota.monthly_usage}/{quota.monthly_scraping_limit}, Daily: {quota.daily_usage}/{quota.daily_scraping_limit}"
            }
        
        return {"allowed": True}


# Create global instance
lead_scraping_service = LeadScrapingService()
