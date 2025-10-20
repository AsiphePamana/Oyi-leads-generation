"""
Google Places Scraping Service
Uses Google Places API to find businesses based on location and type
"""

import os
import requests
from typing import List, Dict, Optional
from app.core.config import settings


class GooglePlacesScraper:
    """Google Places API scraper"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.GOOGLE_MAPS_API_KEY
        self.base_url = "https://maps.googleapis.com/maps/api/place"
        
    def search_places(
        self,
        query: str,
        location: str,
        radius: int = 5000,
        max_results: int = 20
    ) -> List[Dict]:
        """
        Search for places using Google Places API
        
        Args:
            query: Business type or keyword (e.g., "restaurant", "hotel")
            location: Location string (e.g., "New York, NY")
            radius: Search radius in meters (default 5000m = 5km)
            max_results: Maximum number of results to return
            
        Returns:
            List of place dictionaries with business information
        """
        
        # First, geocode the location to get lat/lng
        geocode_url = f"https://maps.googleapis.com/maps/api/geocode/json"
        geocode_params = {
            "address": location,
            "key": self.api_key
        }
        
        geocode_response = requests.get(geocode_url, params=geocode_params)
        geocode_data = geocode_response.json()
        
        if geocode_data.get("status") != "OK":
            raise Exception(f"Geocoding failed: {geocode_data.get('status')}")
        
        lat_lng = geocode_data["results"][0]["geometry"]["location"]
        lat = lat_lng["lat"]
        lng = lat_lng["lng"]
        
        # Search for places
        search_url = f"{self.base_url}/nearbysearch/json"
        search_params = {
            "location": f"{lat},{lng}",
            "radius": radius,
            "keyword": query,
            "key": self.api_key
        }
        
        all_results = []
        next_page_token = None
        
        while len(all_results) < max_results:
            if next_page_token:
                search_params["pagetoken"] = next_page_token
            
            response = requests.get(search_url, params=search_params)
            data = response.json()
            
            if data.get("status") not in ["OK", "ZERO_RESULTS"]:
                raise Exception(f"Places search failed: {data.get('status')}")
            
            results = data.get("results", [])
            all_results.extend(results)
            
            # Check for next page
            next_page_token = data.get("next_page_token")
            if not next_page_token or len(all_results) >= max_results:
                break
            
            # Google requires a short delay before using next_page_token
            import time
            time.sleep(2)
        
        # Limit to max_results
        all_results = all_results[:max_results]
        
        # Get detailed information for each place
        detailed_results = []
        for place in all_results:
            place_id = place.get("place_id")
            if place_id:
                details = self.get_place_details(place_id)
                if details:
                    detailed_results.append(details)
        
        return detailed_results
    
    def get_place_details(self, place_id: str) -> Optional[Dict]:
        """
        Get detailed information about a specific place
        
        Args:
            place_id: Google Place ID
            
        Returns:
            Dictionary with detailed place information
        """
        
        details_url = f"{self.base_url}/details/json"
        params = {
            "place_id": place_id,
            "fields": "name,formatted_address,formatted_phone_number,website,rating,user_ratings_total,types,geometry,opening_hours,business_status",
            "key": self.api_key
        }
        
        response = requests.get(details_url, params=params)
        data = response.json()
        
        if data.get("status") != "OK":
            return None
        
        result = data.get("result", {})
        
        # Extract and format the data
        return {
            "business_name": result.get("name"),
            "address": result.get("formatted_address"),
            "phone": result.get("formatted_phone_number"),
            "website": result.get("website"),
            "rating": result.get("rating"),
            "total_reviews": result.get("user_ratings_total"),
            "business_type": ", ".join(result.get("types", [])),
            "latitude": result.get("geometry", {}).get("location", {}).get("lat"),
            "longitude": result.get("geometry", {}).get("location", {}).get("lng"),
            "is_open": result.get("opening_hours", {}).get("open_now"),
            "business_status": result.get("business_status"),
            "place_id": place_id,
            "source": "google_maps"
        }
    
    def extract_email_from_website(self, website_url: str) -> Optional[str]:
        """
        Try to extract email from website (basic implementation)
        
        Args:
            website_url: Website URL
            
        Returns:
            Email address if found, None otherwise
        """
        try:
            import re
            response = requests.get(website_url, timeout=5)
            text = response.text
            
            # Simple email regex
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            emails = re.findall(email_pattern, text)
            
            if emails:
                # Filter out common non-business emails
                filtered = [e for e in emails if not any(
                    domain in e.lower() for domain in ['example.com', 'sentry.io', 'google.com']
                )]
                return filtered[0] if filtered else None
            
            return None
        except:
            return None


class ApifyGooglePlacesScraper:
    """
    Alternative scraper using Apify (more reliable, requires paid API)
    Recommended for production use
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.APIFY_API_KEY
        self.actor_id = settings.APIFY_GOOGLE_MAPS_ACTOR_ID
        self.base_url = "https://api.apify.com/v2"
    
    def search_places(
        self,
        query: str,
        location: str,
        max_results: int = 20
    ) -> List[Dict]:
        """
        Search for places using Apify's Google Maps scraper
        
        Args:
            query: Search query (e.g., "restaurants in New York")
            location: Location string
            max_results: Maximum number of results
            
        Returns:
            List of place dictionaries
        """
        
        # Prepare Apify actor input
        actor_input = {
            "searchStringsArray": [f"{query} in {location}"],
            "maxCrawledPlacesPerSearch": max_results,
            "language": "en",
            "includeWebsites": True,
            "includePhoneNumbers": True,
            "includeEmails": True
        }
        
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
        
        # Wait for the run to complete
        import time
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
        
        # Get the results
        dataset_id = status_data["data"]["defaultDatasetId"]
        results_url = f"{self.base_url}/datasets/{dataset_id}/items"
        results_response = requests.get(results_url, headers=headers)
        
        if results_response.status_code != 200:
            raise Exception("Failed to fetch results")
        
        results = results_response.json()
        
        # Format the results
        formatted_results = []
        for item in results[:max_results]:
            formatted_results.append({
                "business_name": item.get("title"),
                "address": item.get("address"),
                "phone": item.get("phone"),
                "website": item.get("website"),
                "email": item.get("email"),
                "rating": item.get("totalScore"),
                "total_reviews": item.get("reviewsCount"),
                "business_type": item.get("categoryName"),
                "latitude": item.get("location", {}).get("lat"),
                "longitude": item.get("location", {}).get("lng"),
                "place_id": item.get("placeId"),
                "source": "google_maps_apify"
            })
        
        return formatted_results


def get_scraper(use_apify: bool = True) -> GooglePlacesScraper:
    """
    Factory function to get the appropriate scraper
    
    Args:
        use_apify: If True, use Apify scraper (recommended for production, default=True)
        
    Returns:
        Scraper instance
    """
    if use_apify and settings.APIFY_API_KEY:
        return ApifyGooglePlacesScraper()
    else:
        return GooglePlacesScraper()
