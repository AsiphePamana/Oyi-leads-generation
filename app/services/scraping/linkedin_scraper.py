"""
LinkedIn Scraping Service
Uses Apify to scrape LinkedIn profiles and companies
"""

import requests
from typing import List, Dict, Optional
from app.core.config import settings
import time


class LinkedInScraper:
    """
    LinkedIn scraper using Apify
    Requires Apify API key
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.APIFY_API_KEY
        self.actor_id = settings.APIFY_LINKEDIN_ACTOR_ID or "apify/linkedin-profile-scraper"
        self.base_url = "https://api.apify.com/v2"
    
    def search_profiles(
        self,
        job_title: str,
        location: str,
        company_size: Optional[str] = None,
        industry: Optional[str] = None,
        max_results: int = 20
    ) -> List[Dict]:
        """
        Search for LinkedIn profiles
        
        Args:
            job_title: Job title to search for
            location: Location filter
            company_size: Company size filter
            industry: Industry filter
            max_results: Maximum number of results
            
        Returns:
            List of profile dictionaries
        """
        
        if not self.api_key:
            raise Exception("Apify API key not configured")
        
        # Build search query
        search_query = f"{job_title}"
        if location:
            search_query += f" in {location}"
        
        # Prepare actor input
        actor_input = {
            "searchQuery": search_query,
            "maxResults": max_results,
            "includeContacts": True,
            "includeExperience": True,
            "includeEducation": False,
            "includeSkills": False
        }
        
        if company_size:
            actor_input["companySize"] = company_size
        if industry:
            actor_input["industry"] = industry
        
        # Run the actor
        run_url = f"{self.base_url}/acts/{self.actor_id}/runs"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        response = requests.post(
            run_url,
            json=actor_input,
            headers=headers,
            params={"token": self.api_key}
        )
        
        if response.status_code != 201:
            raise Exception(f"Apify actor run failed: {response.text}")
        
        run_data = response.json()
        run_id = run_data["data"]["id"]
        
        # Wait for completion
        max_wait = 300  # 5 minutes
        waited = 0
        
        while waited < max_wait:
            status_url = f"{self.base_url}/actor-runs/{run_id}"
            status_response = requests.get(status_url, headers=headers)
            status_data = status_response.json()
            
            status = status_data["data"]["status"]
            
            if status == "SUCCEEDED":
                break
            elif status in ["FAILED", "ABORTED", "TIMED-OUT"]:
                raise Exception(f"Apify run failed with status: {status}")
            
            time.sleep(5)
            waited += 5
        
        # Get results
        dataset_id = status_data["data"]["defaultDatasetId"]
        results_url = f"{self.base_url}/datasets/{dataset_id}/items"
        results_response = requests.get(results_url, headers=headers)
        
        if results_response.status_code != 200:
            raise Exception("Failed to fetch results")
        
        results = results_response.json()
        
        # Format results
        formatted_results = []
        for item in results[:max_results]:
            formatted_results.append(self._format_profile(item))
        
        return formatted_results
    
    def scrape_company_employees(
        self,
        company_url: str,
        job_titles: List[str],
        max_results: int = 20
    ) -> List[Dict]:
        """
        Scrape employees from a specific company
        
        Args:
            company_url: LinkedIn company URL
            job_titles: List of job titles to filter
            max_results: Maximum results
            
        Returns:
            List of employee profiles
        """
        
        if not self.api_key:
            raise Exception("Apify API key not configured")
        
        # This would use a company-specific scraper
        # Implementation depends on Apify actor capabilities
        
        return []
    
    def _format_profile(self, profile_data: Dict) -> Dict:
        """Format LinkedIn profile data to our lead format"""
        
        # Extract email if available
        email = None
        if profile_data.get("contactInfo"):
            email = profile_data["contactInfo"].get("email")
        
        # Extract current company
        company = None
        if profile_data.get("experience") and len(profile_data["experience"]) > 0:
            company = profile_data["experience"][0].get("companyName")
        
        return {
            "contact_name": profile_data.get("fullName"),
            "email": email,
            "phone": profile_data.get("contactInfo", {}).get("phone"),
            "company": company,
            "job_title": profile_data.get("headline"),
            "linkedin_url": profile_data.get("profileUrl"),
            "location": profile_data.get("location"),
            "industry": profile_data.get("industry"),
            "source": "linkedin"
        }


class FacebookScraper:
    """
    Facebook/Meta scraping service
    Uses Apify to scrape Facebook business pages
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.apify_key = api_key or settings.APIFY_API_KEY
        self.actor_id = settings.APIFY_FACEBOOK_ACTOR_ID or "apify/facebook-pages-scraper"
        self.base_url = "https://api.apify.com/v2"
    
    def search_business_pages(
        self,
        query: str,
        location: str,
        max_results: int = 20
    ) -> List[Dict]:
        """
        Search for Facebook business pages
        
        Args:
            query: Search query (e.g., "restaurants", "hotels")
            location: Location filter (e.g., "New York, NY")
            max_results: Maximum results
            
        Returns:
            List of business page data
        """
        
        if not self.apify_key:
            raise Exception("Apify API key not configured")
        
        # Build search URL
        search_query = f"{query} in {location}"
        
        # Prepare actor input
        actor_input = {
            "startUrls": [
                {
                    "url": f"https://www.facebook.com/search/pages/?q={search_query.replace(' ', '%20')}"
                }
            ],
            "maxResults": max_results,
            "scrapeAbout": True,
            "scrapeReviews": False,
            "scrapePosts": False,
            "scrapeServices": True
        }
        
        # Run the actor
        run_url = f"{self.base_url}/acts/{self.actor_id}/runs"
        headers = {"Authorization": f"Bearer {self.apify_key}"}
        
        response = requests.post(
            run_url,
            json=actor_input,
            headers=headers,
            params={"token": self.apify_key}
        )
        
        if response.status_code != 201:
            raise Exception(f"Apify actor run failed: {response.text}")
        
        run_data = response.json()
        run_id = run_data["data"]["id"]
        
        # Wait for completion
        max_wait = 300  # 5 minutes
        waited = 0
        
        while waited < max_wait:
            status_url = f"{self.base_url}/actor-runs/{run_id}"
            status_response = requests.get(status_url, headers=headers)
            status_data = status_response.json()
            
            status = status_data["data"]["status"]
            
            if status == "SUCCEEDED":
                break
            elif status in ["FAILED", "ABORTED", "TIMED-OUT"]:
                raise Exception(f"Apify run failed with status: {status}")
            
            time.sleep(5)
            waited += 5
        
        # Get results
        dataset_id = status_data["data"]["defaultDatasetId"]
        results_url = f"{self.base_url}/datasets/{dataset_id}/items"
        results_response = requests.get(results_url, headers=headers)
        
        if results_response.status_code != 200:
            raise Exception("Failed to fetch results")
        
        results = results_response.json()
        
        # Format results
        formatted_results = []
        for item in results[:max_results]:
            formatted_results.append(self._format_page(item))
        
        return formatted_results
    
    def scrape_page_info(self, page_url: str) -> Dict:
        """
        Scrape information from a specific Facebook page
        
        Args:
            page_url: Facebook page URL
            
        Returns:
            Page information
        """
        
        if not self.apify_key:
            raise Exception("Apify API key not configured")
        
        # Prepare actor input
        actor_input = {
            "startUrls": [{"url": page_url}],
            "maxResults": 1,
            "scrapeAbout": True,
            "scrapeReviews": True,
            "scrapePosts": False,
            "scrapeServices": True
        }
        
        # Run the actor
        run_url = f"{self.base_url}/acts/{self.actor_id}/runs"
        headers = {"Authorization": f"Bearer {self.apify_key}"}
        
        response = requests.post(
            run_url,
            json=actor_input,
            headers=headers,
            params={"token": self.apify_key}
        )
        
        if response.status_code != 201:
            raise Exception(f"Apify actor run failed: {response.text}")
        
        run_data = response.json()
        run_id = run_data["data"]["id"]
        
        # Wait for completion
        max_wait = 180  # 3 minutes
        waited = 0
        
        while waited < max_wait:
            status_url = f"{self.base_url}/actor-runs/{run_id}"
            status_response = requests.get(status_url, headers=headers)
            status_data = status_response.json()
            
            status = status_data["data"]["status"]
            
            if status == "SUCCEEDED":
                break
            elif status in ["FAILED", "ABORTED", "TIMED-OUT"]:
                raise Exception(f"Apify run failed with status: {status}")
            
            time.sleep(5)
            waited += 5
        
        # Get results
        dataset_id = status_data["data"]["defaultDatasetId"]
        results_url = f"{self.base_url}/datasets/{dataset_id}/items"
        results_response = requests.get(results_url, headers=headers)
        
        if results_response.status_code != 200:
            raise Exception("Failed to fetch results")
        
        results = results_response.json()
        
        if results:
            return self._format_page(results[0])
        
        return {}
    
    def scrape_pages_by_category(
        self,
        category: str,
        location: str,
        max_results: int = 20
    ) -> List[Dict]:
        """
        Scrape Facebook pages by category
        
        Args:
            category: Business category (e.g., "Restaurant", "Hotel", "Retail")
            location: Location filter
            max_results: Maximum results
            
        Returns:
            List of business pages
        """
        
        if not self.apify_key:
            raise Exception("Apify API key not configured")
        
        # Build category search URL
        search_url = f"https://www.facebook.com/pages/category/{category.lower().replace(' ', '-')}"
        
        # Prepare actor input
        actor_input = {
            "startUrls": [{"url": search_url}],
            "maxResults": max_results,
            "scrapeAbout": True,
            "scrapeReviews": True,
            "scrapePosts": False,
            "scrapeServices": True,
            "location": location
        }
        
        # Run the actor (similar to search_business_pages)
        # Implementation follows same pattern as above
        
        return self.search_business_pages(category, location, max_results)
    
    def _format_page(self, page_data: Dict) -> Dict:
        """Format Facebook page data to our lead format"""
        
        # Extract contact information
        email = None
        phone = None
        website = None
        
        if page_data.get("contactInfo"):
            email = page_data["contactInfo"].get("email")
            phone = page_data["contactInfo"].get("phone")
            website = page_data["contactInfo"].get("website")
        
        # Extract address
        address = None
        city = None
        if page_data.get("address"):
            if isinstance(page_data["address"], dict):
                address = page_data["address"].get("street")
                city = page_data["address"].get("city")
            else:
                address = page_data["address"]
        
        # Extract rating
        rating = page_data.get("rating") or page_data.get("overallStarRating")
        reviews_count = page_data.get("reviewsCount") or page_data.get("ratingCount")
        
        return {
            "company": page_data.get("name") or page_data.get("title"),
            "email": email,
            "phone": phone,
            "website": website,
            "address": address,
            "city": city,
            "facebook_url": page_data.get("url") or page_data.get("pageUrl"),
            "category": page_data.get("category") or page_data.get("categories", [None])[0],
            "rating": rating,
            "reviews_count": reviews_count,
            "likes": page_data.get("likes") or page_data.get("likesCount"),
            "about": page_data.get("about") or page_data.get("description"),
            "source": "facebook"
        }
    
    def extract_email_from_about(self, about_text: str) -> Optional[str]:
        """
        Extract email from about text using regex
        
        Args:
            about_text: About section text
            
        Returns:
            Email if found, None otherwise
        """
        
        import re
        
        if not about_text:
            return None
        
        # Email regex pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        
        matches = re.findall(email_pattern, about_text)
        
        if matches:
            return matches[0]
        
        return None


# Factory function
def get_linkedin_scraper() -> LinkedInScraper:
    """Get LinkedIn scraper instance"""
    return LinkedInScraper()


def get_facebook_scraper() -> FacebookScraper:
    """Get Facebook scraper instance"""
    return FacebookScraper()
