"""
Google Business Scraper Agent
Scrapes Google Maps businesses using Apify
"""

import logging
from typing import Dict, Any, List, Optional
import re

from app.services.apify_service import apify_service
from app.services.hunter_service import hunter_service

logger = logging.getLogger(__name__)


class GoogleBusinessScraper:
    """Google Business/Maps scraping agent"""
    
    def __init__(self):
        self.apify = apify_service
        self.hunter = hunter_service
    
    def scrape_leads(
        self,
        business_type: str,
        location: str,
        max_results: int = 50
    ) -> Dict[str, Any]:
        """
        Scrape Google Maps businesses
        
        Args:
            business_type: Type of business (e.g., "restaurants", "plumbers", "software companies")
            location: Location to search (e.g., "New York, NY", "San Francisco, CA")
            max_results: Maximum number of results
        
        Returns:
            Dict with scraped businesses
        """
        logger.info(f"Starting Google Maps scrape: {business_type} in {location}")
        
        if not self.apify.is_available():
            return {
                "success": False,
                "error": "Apify not configured",
                "leads": []
            }
        
        try:
            # Scrape Google Maps
            result = self.apify.scrape_google_maps(
                search_query=business_type,
                location=location,
                max_results=max_results
            )
            
            if not result.get("success"):
                return result
            
            # Enrich businesses with emails
            enriched_leads = []
            for business in result.get("businesses", []):
                enriched = self._enrich_business(business)
                if enriched:
                    enriched_leads.append(enriched)
            
            return {
                "success": True,
                "platform": "google_maps",
                "leads": enriched_leads,
                "count": len(enriched_leads)
            }
        
        except Exception as e:
            logger.error(f"Error scraping Google Maps: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "leads": []
            }
    
    def _enrich_business(self, business: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Enrich business data with email
        
        Args:
            business: Business data from Google Maps
        
        Returns:
            Enriched business data or None
        """
        try:
            # Extract domain from website
            website = business.get("website", "")
            domain = self._extract_domain(website)
            
            email = None
            email_verified = False
            
            # Try to find email using Hunter.io
            if domain and self.hunter.is_available():
                # Search domain for emails
                domain_result = self.hunter.domain_search(
                    domain=domain,
                    limit=1,
                    type="personal"
                )
                
                if domain_result.get("success") and domain_result.get("emails"):
                    email = domain_result["emails"][0].get("value")
                    
                    # Verify email
                    if email:
                        verify_result = self.hunter.verify_email(email)
                        if verify_result.get("success"):
                            email_verified = verify_result.get("score", 0) > 70
            
            return {
                "company": business.get("name"),
                "email": email,
                "email_verified": email_verified,
                "phone": business.get("phone"),
                "website": website,
                "address": business.get("address"),
                "city": self._extract_city(business.get("address", "")),
                "rating": business.get("rating"),
                "reviews_count": business.get("reviews_count"),
                "category": business.get("category"),
                "latitude": business.get("latitude"),
                "longitude": business.get("longitude"),
                "google_maps_url": business.get("google_url"),
                "source": "google_maps"
            }
        
        except Exception as e:
            logger.error(f"Error enriching business: {str(e)}")
            return None
    
    def _extract_domain(self, url: str) -> Optional[str]:
        """Extract domain from URL"""
        if not url:
            return None
        
        try:
            # Remove protocol
            domain = re.sub(r'https?://(www\.)?', '', url)
            # Remove path
            domain = domain.split('/')[0]
            # Remove port
            domain = domain.split(':')[0]
            return domain
        except:
            return None
    
    def _extract_city(self, address: str) -> Optional[str]:
        """Extract city from address"""
        if not address:
            return None
        
        try:
            # Simple extraction - split by comma and get second-to-last part
            parts = address.split(',')
            if len(parts) >= 2:
                return parts[-2].strip()
            return None
        except:
            return None


# Global instance
google_business_scraper = GoogleBusinessScraper()
