"""
Apify Integration Service
Google Maps and LinkedIn scraping via Apify actors
"""

import requests
import time
import logging
from typing import Dict, Any, Optional, List

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.api_usage import APIProvider
from app.services.api_usage_service import api_usage_service

logger = logging.getLogger(__name__)


class ApifyService:
    """Service for Apify API integration"""
    
    def __init__(self):
        self.api_key = settings.APIFY_API_KEY
        self.base_url = "https://api.apify.com/v2"
        self.google_maps_actor = settings.APIFY_GOOGLE_MAPS_ACTOR_ID
        self.linkedin_actor = settings.APIFY_LINKEDIN_ACTOR_ID
    
    def is_available(self) -> bool:
        """Check if Apify is configured"""
        return bool(self.api_key)
    
    def scrape_google_maps(
        self,
        search_query: str,
        location: Optional[str] = None,
        max_results: int = 20
    ) -> Dict[str, Any]:
        """
        Scrape businesses from Google Maps
        
        Args:
            search_query: What to search for (e.g., "restaurants", "plumbers")
            location: Location to search in (e.g., "New York, NY")
            max_results: Maximum number of results
        
        Returns:
            Dict with scraped businesses
        """
        if not self.is_available():
            return {
                "success": False,
                "error": "Apify API key not configured"
            }
        
        try:
            # Prepare input for the actor
            actor_input = {
                "searchStringsArray": [search_query],
                "maxCrawledPlacesPerSearch": max_results,
                "language": "en"
            }
            
            if location:
                actor_input["locationQuery"] = location
            
            # Run the actor
            response = requests.post(
                f"{self.base_url}/acts/{self.google_maps_actor}/runs",
                params={"token": self.api_key},
                json=actor_input
            )
            
            if response.status_code not in [200, 201]:
                return {
                    "success": False,
                    "error": f"Failed to start actor: {response.status_code}",
                    "details": response.text
                }
            
            run_data = response.json().get("data", {})
            run_id = run_data.get("id")
            
            # Wait for the run to complete
            logger.info(f"Apify run started: {run_id}")
            results = self._wait_for_run(run_id, timeout=300)  # 5 minutes timeout
            
            if not results.get("success"):
                return results
            
            # Format the results
            businesses = []
            for item in results.get("items", []):
                businesses.append({
                    "name": item.get("title"),
                    "address": item.get("address"),
                    "phone": item.get("phone"),
                    "website": item.get("website"),
                    "rating": item.get("totalScore"),
                    "reviews_count": item.get("reviewsCount"),
                    "category": item.get("categoryName"),
                    "latitude": item.get("location", {}).get("lat"),
                    "longitude": item.get("location", {}).get("lng"),
                    "place_id": item.get("placeId"),
                    "google_url": item.get("url")
                })
            
            # Track usage (estimate: $0.002 per result)
            credits_used = len(businesses) * 0.002
            db = SessionLocal()
            try:
                api_usage_service.track_usage(
                    db=db,
                    provider=APIProvider.APIFY_GOOGLE_MAPS,
                    credits_used=credits_used,
                    success=True
                )
            finally:
                db.close()
            
            return {
                "success": True,
                "count": len(businesses),
                "businesses": businesses
            }
        
        except Exception as e:
            logger.error(f"Error scraping Google Maps: {str(e)}")
            
            # Track failed usage
            db = SessionLocal()
            try:
                api_usage_service.track_usage(
                    db=db,
                    provider=APIProvider.APIFY_GOOGLE_MAPS,
                    success=False,
                    error_message=str(e)
                )
            finally:
                db.close()
            
            return {"success": False, "error": str(e)}
    
    def scrape_linkedin_profile(
        self,
        profile_url: str
    ) -> Dict[str, Any]:
        """
        Scrape LinkedIn profile information
        
        Args:
            profile_url: LinkedIn profile URL
        
        Returns:
            Dict with profile data
        """
        if not self.is_available():
            return {
                "success": False,
                "error": "Apify API key not configured"
            }
        
        try:
            # Prepare input for the actor
            actor_input = {
                "startUrls": [{"url": profile_url}]
            }
            
            # Run the actor
            response = requests.post(
                f"{self.base_url}/acts/{self.linkedin_actor}/runs",
                params={"token": self.api_key},
                json=actor_input
            )
            
            if response.status_code not in [200, 201]:
                return {
                    "success": False,
                    "error": f"Failed to start actor: {response.status_code}",
                    "details": response.text
                }
            
            run_data = response.json().get("data", {})
            run_id = run_data.get("id")
            
            # Wait for the run to complete
            logger.info(f"Apify LinkedIn run started: {run_id}")
            results = self._wait_for_run(run_id, timeout=180)  # 3 minutes timeout
            
            if not results.get("success"):
                return results
            
            # Get first result
            items = results.get("items", [])
            if not items:
                return {
                    "success": False,
                    "error": "No profile data found"
                }
            
            profile = items[0]
            
            return {
                "success": True,
                "profile": {
                    "name": profile.get("name"),
                    "headline": profile.get("headline"),
                    "location": profile.get("location"),
                    "about": profile.get("about"),
                    "company": profile.get("company"),
                    "position": profile.get("position"),
                    "connections": profile.get("connectionsCount"),
                    "profile_url": profile.get("url"),
                    "skills": profile.get("skills", []),
                    "experience": profile.get("experience", []),
                    "education": profile.get("education", [])
                }
            }
        
        except Exception as e:
            logger.error(f"Error scraping LinkedIn: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _wait_for_run(
        self,
        run_id: str,
        timeout: int = 300,
        poll_interval: int = 5
    ) -> Dict[str, Any]:
        """
        Wait for an Apify run to complete and get results
        
        Args:
            run_id: Apify run ID
            timeout: Maximum time to wait (seconds)
            poll_interval: How often to check status (seconds)
        
        Returns:
            Dict with run results
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                # Check run status
                response = requests.get(
                    f"{self.base_url}/actor-runs/{run_id}",
                    params={"token": self.api_key}
                )
                
                if response.status_code != 200:
                    return {
                        "success": False,
                        "error": f"Failed to get run status: {response.status_code}"
                    }
                
                run_data = response.json().get("data", {})
                status = run_data.get("status")
                
                logger.info(f"Run {run_id} status: {status}")
                
                if status == "SUCCEEDED":
                    # Get results
                    dataset_id = run_data.get("defaultDatasetId")
                    
                    results_response = requests.get(
                        f"{self.base_url}/datasets/{dataset_id}/items",
                        params={"token": self.api_key}
                    )
                    
                    if results_response.status_code == 200:
                        return {
                            "success": True,
                            "items": results_response.json()
                        }
                    else:
                        return {
                            "success": False,
                            "error": "Failed to get results"
                        }
                
                elif status in ["FAILED", "ABORTED", "TIMED-OUT"]:
                    return {
                        "success": False,
                        "error": f"Run {status.lower()}"
                    }
                
                # Still running, wait and check again
                time.sleep(poll_interval)
            
            except Exception as e:
                logger.error(f"Error waiting for run: {str(e)}")
                return {"success": False, "error": str(e)}
        
        return {
            "success": False,
            "error": "Timeout waiting for run to complete"
        }
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get Apify account information"""
        if not self.is_available():
            return {
                "success": False,
                "error": "Apify API key not configured"
            }
        
        try:
            response = requests.get(
                f"{self.base_url}/users/me",
                params={"token": self.api_key}
            )
            
            if response.status_code == 200:
                data = response.json().get("data", {})
                
                return {
                    "success": True,
                    "username": data.get("username"),
                    "email": data.get("email"),
                    "plan": data.get("plan")
                }
            else:
                return {
                    "success": False,
                    "error": f"API error: {response.status_code}"
                }
        
        except Exception as e:
            logger.error(f"Error getting account info: {str(e)}")
            return {"success": False, "error": str(e)}


# Global instance
apify_service = ApifyService()
