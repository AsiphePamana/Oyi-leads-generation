"""
Lead Deduplication and Location Filtering Service

Handles:
1. Advanced duplicate detection based on business name, location, and business type
2. Strict location matching to prevent leads from wrong locations
3. Intelligent lead filtering before database insertion
"""

import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from difflib import SequenceMatcher
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import time

from app.models.lead import Lead

logger = logging.getLogger(__name__)


class LeadDeduplicationService:
    """Service for advanced lead deduplication and location filtering"""
    
    def __init__(self):
        self.geocoder = Nominatim(user_agent="oyi-lead-generator")
        self.similarity_threshold = 0.85  # 85% similarity for business names
        self.location_radius_km = 5  # 5km radius for location matching
        
    def normalize_business_name(self, name: str) -> str:
        """Normalize business name for comparison"""
        if not name:
            return ""
        
        # Convert to lowercase
        normalized = name.lower().strip()
        
        # Remove common business suffixes/prefixes
        suffixes = [
            r'\b(pty\s*ltd|ltd|llc|inc|corp|corporation|company|co\.|co\b)',
            r'\b(restaurant|hotel|motel|lodge|guesthouse|guest\s*house)',
            r'\b(the\s+)',  # Remove "the" at the beginning
            r'\s*[&+]\s*',  # Remove & and + symbols
        ]
        
        for suffix in suffixes:
            normalized = re.sub(suffix, '', normalized, flags=re.IGNORECASE)
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized
    
    def normalize_location(self, location: str) -> str:
        """Normalize location string for comparison"""
        if not location:
            return ""
        
        normalized = location.lower().strip()
        
        # Remove common location suffixes
        suffixes = [
            r'\b(south\s*africa|sa)\b',
            r'\b(eastern\s*cape|western\s*cape|gauteng|kwazulu\s*natal)\b',
            r'\b(street|st|road|rd|avenue|ave|drive|dr)\b',
        ]
        
        for suffix in suffixes:
            normalized = re.sub(suffix, '', normalized, flags=re.IGNORECASE)
        
        # Remove extra whitespace and punctuation
        normalized = re.sub(r'[,\-\s]+', ' ', normalized).strip()
        
        return normalized
    
    def calculate_business_similarity(self, name1: str, name2: str) -> float:
        """Calculate similarity between two business names"""
        norm1 = self.normalize_business_name(name1)
        norm2 = self.normalize_business_name(name2)
        
        if not norm1 or not norm2:
            return 0.0
        
        return SequenceMatcher(None, norm1, norm2).ratio()
    
    def fuzzy_match_terms(self, term1: str, term2: str, threshold: float = 0.85) -> bool:
        """
        Check if two location terms are similar enough (handles typos)
        
        Args:
            term1: First term to compare
            term2: Second term to compare
            threshold: Similarity threshold (0.0 to 1.0, default 0.85)
        
        Returns:
            True if terms are similar enough, False otherwise
        
        Examples:
            - "queenstowns" vs "queenstown" → 0.95 similarity → True
            - "cape" vs "cape" → 1.0 similarity → True
            - "durban" vs "johannesburg" → 0.0 similarity → False
        """
        if not term1 or not term2:
            return False
        
        # Skip very short terms (less than 3 chars) to avoid false positives
        if len(term1) < 3 or len(term2) < 3:
            return term1.lower() == term2.lower()
        
        similarity = SequenceMatcher(None, term1.lower(), term2.lower()).ratio()
        return similarity >= threshold
    
    def is_location_match(self, target_location: str, business_address: str) -> bool:
        """
        Check if business address matches the target location
        
        Args:
            target_location: The location specified by the user (e.g., "Quigney, Eastern Cape")
            business_address: The address of the scraped business
            
        Returns:
            True if the business is in the target location, False otherwise
        """
        if not target_location or not business_address:
            # If no location specified or no address, accept the lead
            return True
        
        # Normalize both locations
        target_norm = self.normalize_location(target_location)
        address_norm = self.normalize_location(business_address)
        
        # City name aliases (e.g., Port Elizabeth = Gqeberha)
        city_aliases = {
            'port elizabeth': ['gqeberha', 'pe', 'port elizabeth'],
            'gqeberha': ['port elizabeth', 'pe', 'gqeberha'],
            'cape town': ['kaapstad', 'cape town'],
            'durban': ['ethekwini', 'durban'],
            'pretoria': ['tshwane', 'pretoria'],
        }
        
        # Check for city aliases
        for city, aliases in city_aliases.items():
            if city in target_norm:
                # If target has a city with aliases, check if any alias is in address
                if any(alias in address_norm for alias in aliases):
                    logger.debug(f"Location match via alias: '{target_location}' matches '{business_address}'")
                    return True
        
        # Extract key location terms from target
        target_terms = set(target_norm.split())
        address_terms = set(address_norm.split())
        
        # Check if main location terms are present in the address
        # Reduced threshold to 40% for more lenient matching
        if len(target_terms) == 0:
            return True  # If no specific location terms, accept all
        
        # First try exact matching
        matching_terms = target_terms.intersection(address_terms)
        match_ratio = len(matching_terms) / len(target_terms)
        
        if match_ratio >= 0.4:
            logger.debug(f"Location match via exact terms: '{target_location}' vs '{business_address}' = {match_ratio:.2f}")
            return True
        
        # If exact matching fails, try fuzzy matching (handles typos)
        fuzzy_matches = 0
        matched_pairs = []
        
        for target_term in target_terms:
            for address_term in address_terms:
                if self.fuzzy_match_terms(target_term, address_term, threshold=0.85):
                    fuzzy_matches += 1
                    matched_pairs.append(f"{target_term}≈{address_term}")
                    break  # Found a match for this target term, move to next
        
        fuzzy_ratio = fuzzy_matches / len(target_terms)
        
        if fuzzy_ratio >= 0.4:
            logger.info(f"✅ Location match via fuzzy matching: '{target_location}' ≈ '{business_address}'")
            logger.info(f"   Matched pairs: {', '.join(matched_pairs)}")
            logger.info(f"   Fuzzy ratio: {fuzzy_ratio:.2%}")
            return True
        
        logger.debug(f"Location no match: '{target_location}' vs '{business_address}' (exact: {match_ratio:.2f}, fuzzy: {fuzzy_ratio:.2f})")
        return False
    
    def find_duplicate_leads(
        self,
        business_name: str,
        business_address: str,
        business_type: str,
        email: Optional[str],
        phone: Optional[str],
        organization_id: int,
        user_id: int,
        db: Session
    ) -> Optional[Lead]:
        """
        Advanced duplicate detection based on multiple criteria
        
        Args:
            business_name: Name of the business
            business_address: Address of the business  
            business_type: Type/category of business
            email: Email address (if available)
            phone: Phone number (if available)
            organization_id: Organization ID
            db: Database session
            
        Returns:
            Existing Lead if duplicate found, None otherwise
        """
        
        # 1. Exact email match (strongest indicator)
        if email:
            existing = db.query(Lead).filter(
                Lead.email == email,
                Lead.organization_id == organization_id,
                Lead.created_by_user_id == user_id,
                Lead.is_active == True
            ).first()
            if existing:
                logger.info(f"Duplicate found by email: {email} (user: {user_id})")
                return existing
        
        # 2. Exact phone match
        if phone:
            # Clean phone number for comparison
            clean_phone = re.sub(r'[^\d+]', '', phone)
            existing = db.query(Lead).filter(
                Lead.phone.ilike(f"%{clean_phone[-9:]}%"),  # Match last 9 digits
                Lead.organization_id == organization_id,
                Lead.created_by_user_id == user_id,
                Lead.is_active == True
            ).first()
            if existing:
                logger.info(f"Duplicate found by phone: {phone} (user: {user_id})")
                return existing
        
        # 3. Business name + location similarity
        if business_name:
            # Get all leads for this specific user (data isolation)
            potential_duplicates = db.query(Lead).filter(
                Lead.organization_id == organization_id,
                Lead.created_by_user_id == user_id,
                Lead.is_active == True,
                Lead.company.isnot(None)
            ).all()
            
            for existing_lead in potential_duplicates:
                # Calculate business name similarity
                name_similarity = self.calculate_business_similarity(
                    business_name, 
                    existing_lead.company or ""
                )
                
                # Check location similarity if addresses are available
                location_match = True  # Default to True if no address comparison
                if business_address and existing_lead.address:
                    location_match = self.is_location_match(
                        business_address, 
                        existing_lead.address
                    )
                
                # Consider it a duplicate if:
                # - High name similarity (85%+) AND location match
                # - OR exact name match
                if (name_similarity >= self.similarity_threshold and location_match) or name_similarity >= 0.95:
                    logger.info(f"Duplicate found by name+location similarity: {business_name} (similarity: {name_similarity:.2f}, user: {user_id})")
                    return existing_lead
        
        return None
    
    def filter_leads_by_location(
        self,
        leads: List[Dict[str, Any]], 
        target_location: str
    ) -> List[Dict[str, Any]]:
        """
        Filter scraped leads to only include those in the target location
        
        Args:
            leads: List of scraped lead data
            target_location: The exact location specified by user
            
        Returns:
            Filtered list containing only leads from target location
        """
        if not target_location:
            return leads
        
        filtered_leads = []
        
        for lead in leads:
            business_address = lead.get('address', '')
            business_name = lead.get('business_name', lead.get('name', ''))
            
            if self.is_location_match(target_location, business_address):
                filtered_leads.append(lead)
                logger.debug(f"✅ Location match: {business_name} in {business_address}")
            else:
                logger.debug(f"❌ Location mismatch: {business_name} in {business_address} (target: {target_location})")
        
        logger.info(f"Location filtering: {len(filtered_leads)}/{len(leads)} leads match target location '{target_location}'")
        
        return filtered_leads
    
    def get_existing_leads_for_query(
        self,
        query: str,
        location: str,
        organization_id: int,
        db: Session
    ) -> List[str]:
        """
        Get list of business names that already exist for this query+location combination
        
        Args:
            query: Business type query
            location: Target location
            organization_id: Organization ID
            db: Database session
            
        Returns:
            List of normalized business names that already exist
        """
        # Get all leads for this organization that match the business type
        existing_leads = db.query(Lead).filter(
            Lead.organization_id == organization_id,
            Lead.is_active == True,
            or_(
                Lead.job_title.ilike(f"%{query}%"),
                Lead.notes.ilike(f"%{query}%"),
                Lead.source_details.ilike(f"%{query}%")
            )
        ).all()
        
        existing_names = []
        for lead in existing_leads:
            if lead.company:
                # Check if this lead is from the target location
                if not location or self.is_location_match(location, lead.address or ""):
                    normalized_name = self.normalize_business_name(lead.company)
                    existing_names.append(normalized_name)
        
        logger.info(f"Found {len(existing_names)} existing leads for query '{query}' in '{location}'")
        return existing_names


# Global service instance
lead_deduplication_service = LeadDeduplicationService()


def get_lead_deduplication_service() -> LeadDeduplicationService:
    """Get the global lead deduplication service instance"""
    return lead_deduplication_service
