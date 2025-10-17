"""
Data Enrichment Service
Enriches lead data with emails, phone numbers, and additional information
"""

import requests
from typing import Dict, Optional, List
from app.core.config import settings
import re


class HunterIOService:
    """Hunter.io email finder and verification service"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.HUNTER_IO_API_KEY
        self.base_url = "https://api.hunter.io/v2"
    
    def find_email(self, domain: str, first_name: Optional[str] = None, last_name: Optional[str] = None) -> Optional[Dict]:
        """
        Find email address for a person at a company
        
        Args:
            domain: Company domain (e.g., "company.com")
            first_name: Person's first name
            last_name: Person's last name
            
        Returns:
            Dictionary with email and confidence score
        """
        
        if not self.api_key:
            return None
        
        url = f"{self.base_url}/email-finder"
        params = {
            "domain": domain,
            "api_key": self.api_key
        }
        
        if first_name:
            params["first_name"] = first_name
        if last_name:
            params["last_name"] = last_name
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get("data", {}).get("email"):
                return {
                    "email": data["data"]["email"],
                    "confidence": data["data"].get("score", 0),
                    "sources": data["data"].get("sources", []),
                    "verified": data["data"].get("verification", {}).get("result") == "deliverable"
                }
            
            return None
        except Exception as e:
            print(f"Hunter.io email finder error: {e}")
            return None
    
    def domain_search(self, domain: str, limit: int = 10) -> List[Dict]:
        """
        Find all email addresses associated with a domain
        
        Args:
            domain: Company domain
            limit: Maximum number of emails to return
            
        Returns:
            List of email dictionaries
        """
        
        if not self.api_key:
            return []
        
        url = f"{self.base_url}/domain-search"
        params = {
            "domain": domain,
            "limit": limit,
            "api_key": self.api_key
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            emails = []
            for email_data in data.get("data", {}).get("emails", []):
                emails.append({
                    "email": email_data.get("value"),
                    "first_name": email_data.get("first_name"),
                    "last_name": email_data.get("last_name"),
                    "position": email_data.get("position"),
                    "confidence": email_data.get("confidence"),
                    "verified": email_data.get("verification", {}).get("result") == "deliverable"
                })
            
            return emails
        except Exception as e:
            print(f"Hunter.io domain search error: {e}")
            return []
    
    def verify_email(self, email: str) -> Dict:
        """
        Verify if an email address is valid and deliverable
        
        Args:
            email: Email address to verify
            
        Returns:
            Dictionary with verification results
        """
        
        if not self.api_key:
            return {"valid": False, "reason": "No API key"}
        
        url = f"{self.base_url}/email-verifier"
        params = {
            "email": email,
            "api_key": self.api_key
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            result = data.get("data", {})
            return {
                "valid": result.get("result") == "deliverable",
                "score": result.get("score", 0),
                "result": result.get("result"),
                "reason": result.get("reason"),
                "disposable": result.get("disposable", False),
                "webmail": result.get("webmail", False),
                "mx_records": result.get("mx_records", False),
                "smtp_server": result.get("smtp_server", False),
                "smtp_check": result.get("smtp_check", False)
            }
        except Exception as e:
            print(f"Hunter.io email verification error: {e}")
            return {"valid": False, "reason": str(e)}


class LeadEnrichmentService:
    """Main service for enriching lead data"""
    
    def __init__(self):
        self.hunter = HunterIOService()
    
    def extract_domain_from_website(self, website: str) -> Optional[str]:
        """Extract domain from website URL"""
        if not website:
            return None
        
        # Remove protocol
        domain = re.sub(r'https?://(www\.)?', '', website)
        # Remove path
        domain = domain.split('/')[0]
        # Remove port
        domain = domain.split(':')[0]
        
        return domain if domain else None
    
    def enrich_lead(self, lead_data: Dict) -> Dict:
        """
        Enrich lead data with additional information
        
        Args:
            lead_data: Dictionary with lead information
            
        Returns:
            Enriched lead data
        """
        
        enriched = lead_data.copy()
        
        # Extract domain from website
        website = lead_data.get("website")
        if website:
            domain = self.extract_domain_from_website(website)
            enriched["domain"] = domain
            
            # Try to find email if not present
            if not enriched.get("email") and domain:
                # Try domain search first
                emails = self.hunter.domain_search(domain, limit=1)
                if emails:
                    enriched["email"] = emails[0]["email"]
                    enriched["email_confidence"] = emails[0]["confidence"]
                    enriched["email_verified"] = emails[0]["verified"]
                    
                    # Also store contact person info if available
                    if emails[0].get("first_name"):
                        enriched["contact_name"] = f"{emails[0].get('first_name', '')} {emails[0].get('last_name', '')}".strip()
                        enriched["contact_position"] = emails[0].get("position")
        
        # Verify email if present
        if enriched.get("email") and not enriched.get("email_verified"):
            verification = self.hunter.verify_email(enriched["email"])
            enriched["email_verified"] = verification["valid"]
            enriched["email_verification_score"] = verification["score"]
        
        # Extract contact name from business name if not present
        if not enriched.get("contact_name") and enriched.get("business_name"):
            # Simple heuristic: if business name looks like a person's name, use it
            business_name = enriched["business_name"]
            if len(business_name.split()) <= 3 and not any(word in business_name.lower() for word in ['llc', 'inc', 'corp', 'ltd', 'company']):
                enriched["contact_name"] = business_name
        
        # Add enrichment metadata
        enriched["enriched"] = True
        enriched["enrichment_source"] = "hunter_io" if self.hunter.api_key else "basic"
        
        return enriched
    
    def enrich_leads_batch(self, leads: List[Dict]) -> List[Dict]:
        """
        Enrich multiple leads at once
        
        Args:
            leads: List of lead dictionaries
            
        Returns:
            List of enriched lead dictionaries
        """
        
        enriched_leads = []
        for lead in leads:
            try:
                enriched = self.enrich_lead(lead)
                enriched_leads.append(enriched)
            except Exception as e:
                print(f"Error enriching lead {lead.get('business_name')}: {e}")
                # Add original lead with error flag
                lead["enrichment_error"] = str(e)
                enriched_leads.append(lead)
        
        return enriched_leads
    
    def calculate_lead_score(self, lead: Dict) -> int:
        """
        Calculate a lead quality score (0-100)
        
        Args:
            lead: Lead dictionary
            
        Returns:
            Score from 0-100
        """
        
        score = 0
        
        # Has email: +30 points
        if lead.get("email"):
            score += 30
            # Verified email: +10 more
            if lead.get("email_verified"):
                score += 10
        
        # Has phone: +20 points
        if lead.get("phone"):
            score += 20
        
        # Has website: +15 points
        if lead.get("website"):
            score += 15
        
        # Has good rating: +10 points
        rating = lead.get("rating", 0)
        if rating >= 4.0:
            score += 10
        elif rating >= 3.0:
            score += 5
        
        # Has many reviews: +10 points
        reviews = lead.get("total_reviews", 0)
        if reviews >= 100:
            score += 10
        elif reviews >= 50:
            score += 5
        
        # Business is open: +5 points
        if lead.get("is_open"):
            score += 5
        
        return min(score, 100)  # Cap at 100


# Singleton instance
enrichment_service = LeadEnrichmentService()
