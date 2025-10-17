"""
Google Places API Service
Automated lead scraping from Google Places
"""

import googlemaps
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)


class GooglePlacesService:
    """Service for scraping leads from Google Places API"""
    
    def __init__(self):
        """Initialize Google Places client"""
        self.api_key = settings.GOOGLE_PLACES_API_KEY
        self.enabled = settings.GOOGLE_PLACES_ENABLED
        
        if self.enabled and self.api_key:
            try:
                self.client = googlemaps.Client(key=self.api_key)
                logger.info("Google Places API client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Google Places client: {e}")
                self.client = None
        else:
            self.client = None
            logger.warning("Google Places API not configured")
    
    def is_available(self) -> bool:
        """Check if Google Places API is available"""
        return self.client is not None and self.enabled
    
    def search_places(
        self,
        query: str,
        location: Optional[str] = None,
        radius: int = 50000,  # 50km default
        max_results: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Search for places using Google Places API
        
        Args:
            query: Search query (e.g., "restaurants", "dentists")
            location: Location string (e.g., "New York, NY")
            radius: Search radius in meters
            max_results: Maximum number of results to return
            
        Returns:
            List of place dictionaries with basic info
        """
        if not self.is_available():
            logger.error("Google Places API not available")
            return []
        
        try:
            results = []
            
            # If location provided, geocode it first
            if location:
                geocode_result = self.client.geocode(location)
                if not geocode_result:
                    logger.error(f"Could not geocode location: {location}")
                    return []
                
                lat_lng = geocode_result[0]['geometry']['location']
                location_coords = (lat_lng['lat'], lat_lng['lng'])
            else:
                location_coords = None
            
            # Search for places
            if location_coords:
                # Nearby search with location
                places_result = self.client.places_nearby(
                    location=location_coords,
                    keyword=query,
                    radius=radius
                )
            else:
                # Text search without specific location
                places_result = self.client.places(
                    query=query,
                    type='establishment'
                )
            
            # Process results
            if 'results' in places_result:
                for place in places_result['results'][:max_results]:
                    results.append(self._extract_place_info(place))
                
                logger.info(f"Found {len(results)} places for query: {query}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching places: {e}")
            return []
    
    def get_place_details(self, place_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific place
        
        Args:
            place_id: Google Places ID
            
        Returns:
            Detailed place information dictionary
        """
        if not self.is_available():
            logger.error("Google Places API not available")
            return None
        
        try:
            place_details = self.client.place(
                place_id=place_id,
                fields=[
                    'name', 'formatted_address', 'formatted_phone_number',
                    'website', 'rating', 'user_ratings_total',
                    'opening_hours', 'business_status', 'types',
                    'geometry', 'url', 'reviews'
                ]
            )
            
            if 'result' in place_details:
                return self._extract_detailed_info(place_details['result'])
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting place details for {place_id}: {e}")
            return None
    
    def _extract_place_info(self, place: Dict[str, Any]) -> Dict[str, Any]:
        """Extract basic information from place result"""
        return {
            'place_id': place.get('place_id'),
            'name': place.get('name'),
            'address': place.get('vicinity') or place.get('formatted_address'),
            'lat': place.get('geometry', {}).get('location', {}).get('lat'),
            'lng': place.get('geometry', {}).get('location', {}).get('lng'),
            'rating': place.get('rating'),
            'user_ratings_total': place.get('user_ratings_total'),
            'types': place.get('types', []),
            'business_status': place.get('business_status'),
        }
    
    def _extract_detailed_info(self, place: Dict[str, Any]) -> Dict[str, Any]:
        """Extract detailed information from place details result"""
        # Extract opening hours
        opening_hours = None
        if 'opening_hours' in place:
            opening_hours = {
                'open_now': place['opening_hours'].get('open_now'),
                'weekday_text': place['opening_hours'].get('weekday_text', [])
            }
        
        # Extract reviews
        reviews = []
        if 'reviews' in place:
            for review in place['reviews'][:5]:  # Get top 5 reviews
                reviews.append({
                    'author': review.get('author_name'),
                    'rating': review.get('rating'),
                    'text': review.get('text'),
                    'time': review.get('time')
                })
        
        return {
            'place_id': place.get('place_id'),
            'name': place.get('name'),
            'address': place.get('formatted_address'),
            'phone': place.get('formatted_phone_number'),
            'website': place.get('website'),
            'rating': place.get('rating'),
            'user_ratings_total': place.get('user_ratings_total'),
            'types': place.get('types', []),
            'business_status': place.get('business_status'),
            'opening_hours': opening_hours,
            'google_url': place.get('url'),
            'reviews': reviews,
            'lat': place.get('geometry', {}).get('location', {}).get('lat'),
            'lng': place.get('geometry', {}).get('location', {}).get('lng'),
        }
    
    def extract_company_domain(self, website: Optional[str]) -> Optional[str]:
        """
        Extract domain from website URL for email enrichment
        
        Args:
            website: Website URL
            
        Returns:
            Domain name (e.g., "example.com")
        """
        if not website:
            return None
        
        try:
            from urllib.parse import urlparse
            parsed = urlparse(website)
            domain = parsed.netloc or parsed.path
            # Remove www. prefix
            if domain.startswith('www.'):
                domain = domain[4:]
            return domain
        except Exception as e:
            logger.error(f"Error extracting domain from {website}: {e}")
            return None
    
    def format_lead_data(
        self,
        place_details: Dict[str, Any],
        organization_id: int,
        source: str = "google_places"
    ) -> Dict[str, Any]:
        """
        Format place data into lead format for database
        
        Args:
            place_details: Place details from Google
            organization_id: Organization ID
            source: Lead source identifier
            
        Returns:
            Formatted lead data dictionary
        """
        # Extract industry from types
        industry = None
        if place_details.get('types'):
            # Map Google types to industries
            type_mapping = {
                'restaurant': 'Restaurant',
                'cafe': 'Food & Beverage',
                'bar': 'Food & Beverage',
                'dentist': 'Healthcare',
                'doctor': 'Healthcare',
                'hospital': 'Healthcare',
                'lawyer': 'Legal',
                'real_estate_agency': 'Real Estate',
                'gym': 'Fitness',
                'spa': 'Wellness',
                'store': 'Retail',
                'clothing_store': 'Retail',
            }
            
            for place_type in place_details['types']:
                if place_type in type_mapping:
                    industry = type_mapping[place_type]
                    break
            
            if not industry:
                industry = place_details['types'][0].replace('_', ' ').title()
        
        # Extract domain for email enrichment
        domain = self.extract_company_domain(place_details.get('website'))
        
        return {
            'company': place_details.get('name'),
            'website': place_details.get('website'),
            'phone': place_details.get('phone'),
            'address': place_details.get('address'),
            'city': self._extract_city(place_details.get('address')),
            'state': self._extract_state(place_details.get('address')),
            'country': 'USA',  # Default, can be improved
            'industry': industry,
            'organization_id': organization_id,
            'source': source,
            'status': 'new',
            'notes': f"Scraped from Google Places. Rating: {place_details.get('rating', 'N/A')}/5 ({place_details.get('user_ratings_total', 0)} reviews)",
            'metadata': {
                'place_id': place_details.get('place_id'),
                'google_url': place_details.get('google_url'),
                'rating': place_details.get('rating'),
                'reviews_count': place_details.get('user_ratings_total'),
                'business_status': place_details.get('business_status'),
                'types': place_details.get('types', []),
                'lat': place_details.get('lat'),
                'lng': place_details.get('lng'),
                'domain': domain
            }
        }
    
    def _extract_city(self, address: Optional[str]) -> Optional[str]:
        """Extract city from address string"""
        if not address:
            return None
        
        try:
            # Simple extraction - can be improved
            parts = address.split(',')
            if len(parts) >= 2:
                return parts[-2].strip()
        except Exception:
            pass
        
        return None
    
    def _extract_state(self, address: Optional[str]) -> Optional[str]:
        """Extract state from address string"""
        if not address:
            return None
        
        try:
            # Simple extraction - can be improved
            parts = address.split(',')
            if len(parts) >= 1:
                last_part = parts[-1].strip()
                # Extract state code (e.g., "NY 10001" -> "NY")
                state_parts = last_part.split()
                if len(state_parts) >= 2:
                    return state_parts[0]
        except Exception:
            pass
        
        return None


# Create singleton instance
google_places_service = GooglePlacesService()
