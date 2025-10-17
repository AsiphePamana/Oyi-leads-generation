"""
Hunter.io Integration Service
Email verification and email finding
"""

import requests
import logging
from typing import Dict, Any, Optional, List

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.api_usage import APIProvider
from app.services.api_usage_service import api_usage_service

logger = logging.getLogger(__name__)


class HunterService:
    """Service for Hunter.io API integration"""
    
    def __init__(self):
        self.api_key = settings.HUNTER_IO_API_KEY
        self.base_url = "https://api.hunter.io/v2"
    
    def is_available(self) -> bool:
        """Check if Hunter.io is configured"""
        return bool(self.api_key)
    
    def verify_email(self, email: str) -> Dict[str, Any]:
        """
        Verify if an email address is valid and deliverable
        
        Args:
            email: Email address to verify
        
        Returns:
            Dict with verification results
        """
        if not self.is_available():
            return {
                "success": False,
                "error": "Hunter.io API key not configured"
            }
        
        try:
            response = requests.get(
                f"{self.base_url}/email-verifier",
                params={
                    "email": email,
                    "api_key": self.api_key
                }
            )
            
            if response.status_code == 200:
                data = response.json().get("data", {})
                
                # Track usage (1 request = 1 credit)
                db = SessionLocal()
                try:
                    api_usage_service.track_usage(
                        db=db,
                        provider=APIProvider.HUNTER_IO,
                        credits_used=1.0,
                        success=True
                    )
                finally:
                    db.close()
                
                return {
                    "success": True,
                    "email": email,
                    "status": data.get("status"),  # valid, invalid, accept_all, unknown
                    "score": data.get("score"),  # 0-100
                    "result": data.get("result"),  # deliverable, undeliverable, risky
                    "regexp": data.get("regexp"),
                    "gibberish": data.get("gibberish"),
                    "disposable": data.get("disposable"),
                    "webmail": data.get("webmail"),
                    "mx_records": data.get("mx_records"),
                    "smtp_server": data.get("smtp_server"),
                    "smtp_check": data.get("smtp_check"),
                    "accept_all": data.get("accept_all"),
                    "block": data.get("block")
                }
            else:
                # Track failed usage
                db = SessionLocal()
                try:
                    api_usage_service.track_usage(
                        db=db,
                        provider=APIProvider.HUNTER_IO,
                        success=False,
                        error_message=f"API error: {response.status_code}"
                    )
                finally:
                    db.close()
                
                return {
                    "success": False,
                    "error": f"API error: {response.status_code}",
                    "details": response.text
                }
        
        except Exception as e:
            logger.error(f"Error verifying email: {str(e)}")
            
            # Track failed usage
            db = SessionLocal()
            try:
                api_usage_service.track_usage(
                    db=db,
                    provider=APIProvider.HUNTER_IO,
                    success=False,
                    error_message=str(e)
                )
            finally:
                db.close()
            
            return {"success": False, "error": str(e)}
    
    def find_email(
        self,
        domain: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        full_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Find email address for a person at a company
        
        Args:
            domain: Company domain (e.g., "google.com")
            first_name: Person's first name
            last_name: Person's last name
            full_name: Full name (alternative to first/last)
        
        Returns:
            Dict with found email and confidence score
        """
        if not self.is_available():
            return {
                "success": False,
                "error": "Hunter.io API key not configured"
            }
        
        try:
            params = {
                "domain": domain,
                "api_key": self.api_key
            }
            
            if first_name:
                params["first_name"] = first_name
            if last_name:
                params["last_name"] = last_name
            if full_name:
                params["full_name"] = full_name
            
            response = requests.get(
                f"{self.base_url}/email-finder",
                params=params
            )
            
            if response.status_code == 200:
                data = response.json().get("data", {})
                
                return {
                    "success": True,
                    "email": data.get("email"),
                    "score": data.get("score"),
                    "first_name": data.get("first_name"),
                    "last_name": data.get("last_name"),
                    "position": data.get("position"),
                    "twitter": data.get("twitter"),
                    "linkedin_url": data.get("linkedin_url"),
                    "phone_number": data.get("phone_number"),
                    "company": data.get("company"),
                    "sources": data.get("sources", [])
                }
            else:
                return {
                    "success": False,
                    "error": f"API error: {response.status_code}",
                    "details": response.text
                }
        
        except Exception as e:
            logger.error(f"Error finding email: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def domain_search(
        self,
        domain: str,
        limit: int = 10,
        offset: int = 0,
        type: str = "personal"  # personal or generic
    ) -> Dict[str, Any]:
        """
        Get all email addresses for a domain
        
        Args:
            domain: Company domain
            limit: Number of results (max 100)
            offset: Pagination offset
            type: Email type (personal or generic)
        
        Returns:
            Dict with list of emails
        """
        if not self.is_available():
            return {
                "success": False,
                "error": "Hunter.io API key not configured"
            }
        
        try:
            response = requests.get(
                f"{self.base_url}/domain-search",
                params={
                    "domain": domain,
                    "limit": min(limit, 100),
                    "offset": offset,
                    "type": type,
                    "api_key": self.api_key
                }
            )
            
            if response.status_code == 200:
                data = response.json().get("data", {})
                
                return {
                    "success": True,
                    "domain": domain,
                    "disposable": data.get("disposable"),
                    "webmail": data.get("webmail"),
                    "accept_all": data.get("accept_all"),
                    "pattern": data.get("pattern"),
                    "organization": data.get("organization"),
                    "emails": [
                        {
                            "value": email.get("value"),
                            "type": email.get("type"),
                            "confidence": email.get("confidence"),
                            "first_name": email.get("first_name"),
                            "last_name": email.get("last_name"),
                            "position": email.get("position"),
                            "department": email.get("department"),
                            "linkedin": email.get("linkedin"),
                            "twitter": email.get("twitter")
                        }
                        for email in data.get("emails", [])
                    ]
                }
            else:
                return {
                    "success": False,
                    "error": f"API error: {response.status_code}",
                    "details": response.text
                }
        
        except Exception as e:
            logger.error(f"Error searching domain: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information and usage"""
        if not self.is_available():
            return {
                "success": False,
                "error": "Hunter.io API key not configured"
            }
        
        try:
            response = requests.get(
                f"{self.base_url}/account",
                params={"api_key": self.api_key}
            )
            
            if response.status_code == 200:
                data = response.json().get("data", {})
                
                return {
                    "success": True,
                    "email": data.get("email"),
                    "plan_name": data.get("plan_name"),
                    "plan_level": data.get("plan_level"),
                    "requests": {
                        "used": data.get("requests", {}).get("used", 0),
                        "available": data.get("requests", {}).get("available", 0)
                    },
                    "team_id": data.get("team_id")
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
hunter_service = HunterService()
