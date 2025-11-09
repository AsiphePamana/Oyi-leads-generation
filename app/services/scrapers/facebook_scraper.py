"""
Facebook Scraper Agent
Scrapes Facebook pages and businesses using Apify
"""

import logging
import time
import re
from typing import Dict, Any, List, Optional
from apify_client import ApifyClient
from app.core.config import settings

logger = logging.getLogger(__name__)


class FacebookScraper:
    """Facebook scraping agent using Apify"""
    
    def __init__(self):
        """Initialize Apify client for Facebook scraping"""
        self.client = ApifyClient(settings.APIFY_API_KEY)
        self.actor_id = settings.APIFY_FACEBOOK_ACTOR_ID
        logger.info(f"✅ Facebook scraper initialized with Apify actor: {self.actor_id}")
    
    def search_business_pages(
        self,
        query: str,
        location: str,
        max_results: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Search and scrape Facebook business pages using Apify
        
        Args:
            query: Search query (e.g., "restaurants", "hotels")
            location: Location to search
            max_results: Maximum number of results
        
        Returns:
            List of scraped Facebook pages
        """
        logger.info(f"🔍 Searching Facebook: {query} in {location} (max: {max_results})")
        
        try:
            # Construct search query for Facebook
            search_query = f"{query} {location}"
            
            # Apify Facebook Pages Scraper input
            run_input = {
                "startUrls": [{"url": f"https://www.facebook.com/search/pages/?q={search_query}"}],
                "maxResults": max_results,
                "proxyConfiguration": {"useApifyProxy": True},
                "resultsLimit": max_results
            }
            
            logger.info(f"🚀 Starting Apify actor run for Facebook scraping...")
            
            # Run the Apify actor
            run = self.client.actor(self.actor_id).call(run_input=run_input)
            
            # Fetch results
            results = []
            for item in self.client.dataset(run["defaultDatasetId"]).iterate_items():
                # Extract and normalize data
                page_data = {
                    "business_name": item.get("name", "Unknown"),
                    "facebook_url": item.get("url", ""),
                    "category": item.get("categories", [""])[0] if item.get("categories") else "",
                    "address": item.get("address", ""),
                    "phone": self._extract_phone(item.get("phone", "")),
                    "website": item.get("website", ""),
                    "email": self._extract_email(item.get("about", "") or item.get("description", "")),
                    "rating": item.get("rating"),
                    "likes": item.get("likes", 0),
                    "about": item.get("about", ""),
                    "source": "facebook_apify"
                }
                
                results.append(page_data)
                
                if len(results) >= max_results:
                    break
            
            logger.info(f"✅ Scraped {len(results)} Facebook pages")
            return results
            
        except Exception as e:
            logger.error(f"❌ Facebook scraping error: {e}")
            return []
    
    def scrape_page(self, page_url: str) -> Dict[str, Any]:
        """
        Scrape a single Facebook page using Apify
        
        Args:
            page_url: Facebook page URL
        
        Returns:
            Dict with page data
        """
        logger.info(f"🔍 Scraping Facebook page: {page_url}")
        
        try:
            run_input = {
                "startUrls": [{"url": page_url}],
                "maxResults": 1,
                "proxyConfiguration": {"useApifyProxy": True}
            }
            
            # Run the actor
            run = self.client.actor(self.actor_id).call(run_input=run_input)
            
            # Get first result
            for item in self.client.dataset(run["defaultDatasetId"]).iterate_items():
                return {
                    "success": True,
                    "business_name": item.get("name", "Unknown"),
                    "facebook_url": item.get("url", ""),
                    "category": item.get("categories", [""])[0] if item.get("categories") else "",
                    "address": item.get("address", ""),
                    "phone": self._extract_phone(item.get("phone", "")),
                    "website": item.get("website", ""),
                    "email": self._extract_email(item.get("about", "") or item.get("description", "")),
                    "rating": item.get("rating"),
                    "likes": item.get("likes", 0),
                    "about": item.get("about", "")
                }
            
            return {"success": False, "error": "No data found"}
            
        except Exception as e:
            logger.error(f"❌ Error scraping Facebook page: {e}")
            return {"success": False, "error": str(e)}
    
    def _extract_phone(self, phone_text: str) -> Optional[str]:
        """Extract and normalize phone number"""
        if not phone_text:
            return None
        
        # Remove common formatting
        phone = re.sub(r'[^\d+]', '', phone_text)
        
        # Return if it looks like a valid phone number
        if len(phone) >= 10:
            return phone_text.strip()
        
        return None
    
    def _extract_email(self, text: str) -> Optional[str]:
        """Extract email from text using regex"""
        if not text:
            return None
        
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        
        if matches:
            return matches[0].lower()
        
        return None
    
    def extract_email_from_about(self, about_text: str) -> Optional[str]:
        """
        Extract email from Facebook page about text
        
        Args:
            about_text: About section text
        
        Returns:
            Extracted email or None
        """
        return self._extract_email(about_text)


# Global instance
facebook_scraper = FacebookScraper()
