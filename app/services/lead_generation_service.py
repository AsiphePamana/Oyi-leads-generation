"""
Lead Generation Orchestrator Service
Coordinates scraping across different platforms
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

from app.services.scrapers.linkedin_scraper import linkedin_scraper
from app.services.scrapers.google_business_scraper import google_business_scraper
from app.services.scrapers.facebook_scraper import facebook_scraper

logger = logging.getLogger(__name__)


class LeadGenerationService:
    """Unified lead generation service"""
    
    def __init__(self):
        self.scrapers = {
            "linkedin": linkedin_scraper,
            "google_maps": google_business_scraper,
            "facebook": facebook_scraper
        }
    
    async def generate_leads(
        self,
        platform: str,
        filters: Dict[str, Any],
        max_results: int = 50,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Generate leads from specified platform
        
        Args:
            platform: Platform to scrape ("linkedin", "google_maps", "facebook")
            filters: Platform-specific filters
            max_results: Maximum number of leads
            progress_callback: Optional callback for progress updates
        
        Returns:
            Dict with generated leads
        """
        logger.info(f"Generating {max_results} leads from {platform}")
        
        if platform not in self.scrapers:
            return {
                "success": False,
                "error": f"Unknown platform: {platform}",
                "leads": []
            }
        
        try:
            # Update progress
            if progress_callback:
                await progress_callback({
                    "status": "starting",
                    "message": f"Initializing {platform} scraper...",
                    "progress": 0
                })
            
            scraper = self.scrapers[platform]
            
            # Platform-specific scraping
            if platform == "linkedin":
                result = scraper.scrape_leads(
                    target_industry=filters.get("industry", ""),
                    location=filters.get("location", ""),
                    job_titles=filters.get("job_titles", []),
                    company_size=filters.get("company_size"),
                    max_results=max_results
                )
            
            elif platform == "google_maps":
                if progress_callback:
                    await progress_callback({
                        "status": "scraping",
                        "message": "Scraping Google Maps...",
                        "progress": 25
                    })
                
                result = scraper.scrape_leads(
                    business_type=filters.get("business_type", ""),
                    location=filters.get("location", ""),
                    max_results=max_results
                )
                
                if progress_callback:
                    await progress_callback({
                        "status": "enriching",
                        "message": "Finding and verifying emails...",
                        "progress": 75
                    })
            
            elif platform == "facebook":
                result = scraper.scrape_leads(
                    page_category=filters.get("page_category", ""),
                    location=filters.get("location", ""),
                    max_results=max_results
                )
            
            else:
                result = {"success": False, "error": "Platform not implemented"}
            
            # Update progress
            if progress_callback:
                await progress_callback({
                    "status": "completed",
                    "message": f"Generated {result.get('count', 0)} leads",
                    "progress": 100
                })
            
            # Add metadata
            result["platform"] = platform
            result["generated_at"] = datetime.now(timezone.utc).isoformat()
            result["filters"] = filters
            
            return result
        
        except Exception as e:
            logger.error(f"Error generating leads: {str(e)}")
            
            if progress_callback:
                await progress_callback({
                    "status": "error",
                    "message": f"Error: {str(e)}",
                    "progress": 0
                })
            
            return {
                "success": False,
                "error": str(e),
                "leads": []
            }
    
    def validate_filters(self, platform: str, filters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate filters for a platform
        
        Args:
            platform: Platform name
            filters: Filters to validate
        
        Returns:
            Dict with validation result
        """
        errors = []
        
        if platform == "linkedin":
            if not filters.get("industry"):
                errors.append("Industry is required")
            if not filters.get("location"):
                errors.append("Location is required")
            if not filters.get("job_titles"):
                errors.append("At least one job title is required")
        
        elif platform == "google_maps":
            if not filters.get("business_type"):
                errors.append("Business type is required")
            if not filters.get("location"):
                errors.append("Location is required")
        
        elif platform == "facebook":
            if not filters.get("page_category"):
                errors.append("Page category is required")
            if not filters.get("location"):
                errors.append("Location is required")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }


# Global instance
lead_generation_service = LeadGenerationService()
