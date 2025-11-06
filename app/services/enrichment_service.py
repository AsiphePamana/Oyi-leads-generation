"""
Data Enrichment Service
Enriches lead data with emails, phone numbers, and additional information
"""

import requests
import httpx
import asyncio
from typing import Dict, Optional, List
from app.core.config import settings
import re
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)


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
        self.hunter_requests_count = 0
        self.hunter_quota_limit = 50  # Free tier limit
    
    def check_hunter_quota(self) -> bool:
        """Check if Hunter.io quota is available"""
        if self.hunter_requests_count >= self.hunter_quota_limit:
            logger.warning(f"Hunter.io quota exhausted ({self.hunter_requests_count}/{self.hunter_quota_limit})")
            return False
        return True
    
    async def scrape_email_from_website(self, website_url: str) -> Optional[str]:
        """
        Scrape email address from a business website using httpx + BeautifulSoup
        
        Args:
            website_url: URL of the business website
            
        Returns:
            Email address if found, None otherwise
        """
        try:
            # Ensure URL has protocol
            if not website_url.startswith(('http://', 'https://')):
                website_url = 'https://' + website_url
            
            # Set timeout and headers
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                response = await client.get(website_url, headers=headers)
                response.raise_for_status()
                
                # Parse HTML
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Email regex pattern
                email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
                
                # Find all emails in the HTML
                text_content = soup.get_text()
                emails = re.findall(email_pattern, text_content)
                
                # Also check mailto links
                mailto_links = soup.find_all('a', href=re.compile(r'^mailto:'))
                for link in mailto_links:
                    mailto_email = link.get('href', '').replace('mailto:', '').split('?')[0]
                    if mailto_email and '@' in mailto_email:
                        emails.append(mailto_email)
                
                # Filter out invalid/fake emails
                valid_emails = []
                fake_patterns = [
                    'example.com', 'test.com', 'yourdomain', 'email.com', 
                    'domain.com', 'yoursite', 'placeholder', 'sample.com',
                    'noreply', 'no-reply', 'donotreply'
                ]
                
                for email in emails:
                    email = email.lower().strip()
                    # Check if email is valid and not fake
                    if '@' in email and '.' in email.split('@')[-1]:
                        if not any(fake in email.lower() for fake in fake_patterns):
                            valid_emails.append(email)
                
                if valid_emails:
                    # Return the first valid email found
                    best_email = valid_emails[0]
                    logger.info(f"✅ Website scraping found email: {best_email} from {website_url}")
                    return best_email
                
                logger.info(f"No valid email found on website: {website_url}")
                return None
                
        except httpx.TimeoutException:
            logger.warning(f"Timeout scraping website: {website_url}")
            return None
        except httpx.HTTPError as e:
            logger.warning(f"HTTP error scraping website {website_url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error scraping website {website_url}: {e}")
            return None
    
    async def scrape_emails_batch(self, websites: List[str]) -> Dict[str, Optional[str]]:
        """
        Scrape emails from multiple websites in parallel
        
        Args:
            websites: List of website URLs
            
        Returns:
            Dictionary mapping website URL to email (or None)
        """
        tasks = [self.scrape_email_from_website(url) for url in websites]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        email_map = {}
        for website, result in zip(websites, results):
            if isinstance(result, Exception):
                logger.error(f"Exception scraping {website}: {result}")
                email_map[website] = None
            else:
                email_map[website] = result
        
        return email_map
    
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
    
    async def enrich_lead(self, lead_data: Dict) -> Dict:
        """
        Enrich lead data with multi-layer approach:
        Layer 1: Apify (already collected)
        Layer 2: Website scraping (httpx + BeautifulSoup)
        Layer 3: Hunter.io domain search + verification
        
        Args:
            lead_data: Dictionary with lead information
            
        Returns:
            Enriched lead data with email, phone, and verification info
        """
        
        enriched = lead_data.copy()
        email = enriched.get("email")
        email_source = None
        
        # Layer 1: Check if Apify already found an email
        if email:
            email_source = "apify_google_maps"
            logger.info(f"✅ Layer 1 (Apify): Email already present for {enriched.get('business_name')}: {email}")
        
        # Layer 2: Try website scraping if no email yet
        website = lead_data.get("website")
        if not email and website:
            logger.info(f"🔍 Layer 2: Attempting website scraping for {enriched.get('business_name')}")
            scraped_email = await self.scrape_email_from_website(website)
            if scraped_email:
                email = scraped_email
                email_source = "website_scraping"
                enriched["email"] = email
                logger.info(f"✅ Layer 2 (Website): Email found: {email}")
        
        # Layer 3: Try Hunter.io if still no email and quota available
        if not email and website and self.check_hunter_quota():
            domain = self.extract_domain_from_website(website)
            enriched["domain"] = domain
            
            if domain:
                logger.info(f"🔍 Layer 3: Attempting Hunter.io domain search for {enriched.get('business_name')}")
                self.hunter_requests_count += 1
                emails = self.hunter.domain_search(domain, limit=1)
                if emails:
                    email = emails[0]["email"]
                    email_source = "hunter_io_domain_search"
                    enriched["email"] = email
                    enriched["email_confidence"] = emails[0]["confidence"]
                    enriched["email_verified"] = emails[0]["verified"]
                    logger.info(f"✅ Layer 3 (Hunter.io): Email found: {email}")
                    
                    # Store contact person info if available
                    if emails[0].get("first_name"):
                        enriched["contact_name"] = f"{emails[0].get('first_name', '')} {emails[0].get('last_name', '')}".strip()
                        enriched["contact_position"] = emails[0].get("position")
        
        # Verify email if found and not already verified
        if email and not enriched.get("email_verified") and self.check_hunter_quota():
            logger.info(f"🔍 Verifying email: {email}")
            self.hunter_requests_count += 1
            verification = self.hunter.verify_email(email)
            enriched["email_verified"] = verification["valid"]
            enriched["email_verification_score"] = verification["score"]
            logger.info(f"✅ Email verification: {verification['valid']} (score: {verification['score']})")
        
        # Add email source metadata
        if email:
            enriched["email_source"] = email_source
            enriched["has_email"] = True
        else:
            enriched["has_email"] = False
            logger.warning(f"⚠️ No email found for {enriched.get('business_name')} after all layers")
        
        # Track phone number availability
        enriched["has_phone"] = bool(enriched.get("phone"))
        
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
    
    async def enrich_leads_batch(self, leads: List[Dict]) -> List[Dict]:
        """
        Enrich multiple leads at once using async parallel processing
        
        Args:
            leads: List of lead dictionaries
            
        Returns:
            List of enriched lead dictionaries
        """
        
        # Process all leads in parallel using asyncio
        tasks = []
        for lead in leads:
            tasks.append(self.enrich_lead(lead))
        
        # Gather results with exception handling
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        enriched_leads = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Error enriching lead {leads[i].get('business_name')}: {result}")
                # Add original lead with error flag
                leads[i]["enrichment_error"] = str(result)
                enriched_leads.append(leads[i])
            else:
                enriched_leads.append(result)
        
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
