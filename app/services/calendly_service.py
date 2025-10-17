"""
Calendly Integration Service
Handles meeting scheduling via Calendly API
"""

import requests
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)


class CalendlyService:
    """Service for Calendly API integration"""
    
    def __init__(self):
        self.api_key = settings.CALENDLY_API_KEY
        self.user_uri = settings.CALENDLY_USER_URI
        self.event_type_uri = settings.CALENDLY_EVENT_TYPE_URI
        self.base_url = "https://api.calendly.com"
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def is_available(self) -> bool:
        """Check if Calendly is configured"""
        return bool(self.api_key and self.user_uri)
    
    def get_user_info(self) -> Dict[str, Any]:
        """Get current user information"""
        if not self.is_available():
            return {"success": False, "error": "Calendly not configured"}
        
        try:
            response = requests.get(
                f"{self.base_url}/users/me",
                headers=self.headers
            )
            
            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            else:
                return {
                    "success": False,
                    "error": f"API error: {response.status_code}",
                    "details": response.text
                }
        except Exception as e:
            logger.error(f"Error getting user info: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_event_types(self) -> Dict[str, Any]:
        """Get available event types (meeting types)"""
        if not self.is_available():
            return {"success": False, "error": "Calendly not configured"}
        
        try:
            response = requests.get(
                f"{self.base_url}/event_types",
                headers=self.headers,
                params={"user": self.user_uri}
            )
            
            if response.status_code == 200:
                data = response.json()
                event_types = data.get("collection", [])
                
                return {
                    "success": True,
                    "event_types": [
                        {
                            "name": et.get("name"),
                            "uri": et.get("uri"),
                            "scheduling_url": et.get("scheduling_url"),
                            "duration": et.get("duration"),
                            "description": et.get("description")
                        }
                        for et in event_types
                    ]
                }
            else:
                return {
                    "success": False,
                    "error": f"API error: {response.status_code}"
                }
        except Exception as e:
            logger.error(f"Error getting event types: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def create_scheduling_link(
        self,
        lead_email: str,
        lead_name: str,
        event_type_uri: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a personalized scheduling link for a lead
        
        Args:
            lead_email: Lead's email address
            lead_name: Lead's name
            event_type_uri: Specific event type URI (optional)
        
        Returns:
            Dict with scheduling URL
        """
        if not self.is_available():
            return {"success": False, "error": "Calendly not configured"}
        
        # Use default event type if not specified
        event_uri = event_type_uri or self.event_type_uri
        
        if not event_uri:
            # Get first available event type
            event_types = self.get_event_types()
            if event_types.get("success") and event_types.get("event_types"):
                event_uri = event_types["event_types"][0]["uri"]
            else:
                return {
                    "success": False,
                    "error": "No event types available"
                }
        
        try:
            # Get event type details to get scheduling URL
            response = requests.get(
                f"{self.base_url}/event_types/{event_uri.split('/')[-1]}",
                headers=self.headers
            )
            
            if response.status_code == 200:
                event_data = response.json().get("resource", {})
                scheduling_url = event_data.get("scheduling_url")
                
                # Add prefill parameters
                prefill_params = f"?email={lead_email}&name={lead_name}"
                full_url = scheduling_url + prefill_params
                
                return {
                    "success": True,
                    "scheduling_url": full_url,
                    "event_name": event_data.get("name"),
                    "duration": event_data.get("duration")
                }
            else:
                return {
                    "success": False,
                    "error": f"API error: {response.status_code}"
                }
        except Exception as e:
            logger.error(f"Error creating scheduling link: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_scheduled_events(
        self,
        invitee_email: Optional[str] = None,
        min_start_time: Optional[datetime] = None,
        max_start_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get scheduled events
        
        Args:
            invitee_email: Filter by invitee email
            min_start_time: Minimum start time
            max_start_time: Maximum start time
        
        Returns:
            Dict with scheduled events
        """
        if not self.is_available():
            return {"success": False, "error": "Calendly not configured"}
        
        try:
            params = {"user": self.user_uri}
            
            if invitee_email:
                params["invitee_email"] = invitee_email
            if min_start_time:
                params["min_start_time"] = min_start_time.isoformat()
            if max_start_time:
                params["max_start_time"] = max_start_time.isoformat()
            
            response = requests.get(
                f"{self.base_url}/scheduled_events",
                headers=self.headers,
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                events = data.get("collection", [])
                
                return {
                    "success": True,
                    "events": [
                        {
                            "name": event.get("name"),
                            "status": event.get("status"),
                            "start_time": event.get("start_time"),
                            "end_time": event.get("end_time"),
                            "location": event.get("location"),
                            "uri": event.get("uri")
                        }
                        for event in events
                    ]
                }
            else:
                return {
                    "success": False,
                    "error": f"API error: {response.status_code}"
                }
        except Exception as e:
            logger.error(f"Error getting scheduled events: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def cancel_event(self, event_uri: str, reason: Optional[str] = None) -> Dict[str, Any]:
        """
        Cancel a scheduled event
        
        Args:
            event_uri: Event URI to cancel
            reason: Cancellation reason
        
        Returns:
            Dict with success status
        """
        if not self.is_available():
            return {"success": False, "error": "Calendly not configured"}
        
        try:
            payload = {}
            if reason:
                payload["reason"] = reason
            
            response = requests.post(
                f"{self.base_url}/scheduled_events/{event_uri.split('/')[-1]}/cancellation",
                headers=self.headers,
                json=payload
            )
            
            if response.status_code in [200, 201]:
                return {"success": True, "message": "Event cancelled"}
            else:
                return {
                    "success": False,
                    "error": f"API error: {response.status_code}"
                }
        except Exception as e:
            logger.error(f"Error cancelling event: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def create_webhook(self, webhook_url: str, events: List[str]) -> Dict[str, Any]:
        """
        Create a webhook subscription
        
        Args:
            webhook_url: Your webhook endpoint URL
            events: List of events to subscribe to
                   (e.g., ['invitee.created', 'invitee.canceled'])
        
        Returns:
            Dict with webhook details
        """
        if not self.is_available():
            return {"success": False, "error": "Calendly not configured"}
        
        try:
            payload = {
                "url": webhook_url,
                "events": events,
                "organization": self.user_uri.replace("/users/", "/organizations/"),
                "scope": "organization"
            }
            
            response = requests.post(
                f"{self.base_url}/webhook_subscriptions",
                headers=self.headers,
                json=payload
            )
            
            if response.status_code in [200, 201]:
                data = response.json()
                return {
                    "success": True,
                    "webhook": data.get("resource", {})
                }
            else:
                return {
                    "success": False,
                    "error": f"API error: {response.status_code}",
                    "details": response.text
                }
        except Exception as e:
            logger.error(f"Error creating webhook: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def verify_webhook_signature(
        self,
        payload: str,
        signature: str
    ) -> bool:
        """
        Verify webhook signature for security
        
        Args:
            payload: Raw webhook payload
            signature: Signature from Calendly-Webhook-Signature header
        
        Returns:
            True if signature is valid
        """
        import hmac
        import hashlib
        
        if not settings.CALENDLY_WEBHOOK_SECRET:
            logger.warning("Webhook secret not configured")
            return True  # Allow in development
        
        try:
            expected_signature = hmac.new(
                settings.CALENDLY_WEBHOOK_SECRET.encode(),
                payload.encode(),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(signature, expected_signature)
        except Exception as e:
            logger.error(f"Error verifying webhook signature: {str(e)}")
            return False
    
    def get_scheduling_url(self, event_type_uri: Optional[str] = None) -> str:
        """
        Get scheduling URL for default or specified event type
        
        Args:
            event_type_uri: Specific event type URI (optional)
            
        Returns:
            Scheduling URL string
        """
        if not self.is_available():
            return ""
        
        # Use configured event type or get first available
        event_uri = event_type_uri or self.event_type_uri
        
        if not event_uri:
            event_types = self.get_event_types()
            if event_types.get("success") and event_types.get("event_types"):
                return event_types["event_types"][0]["scheduling_url"]
        
        # Get scheduling URL from event type
        try:
            response = requests.get(
                f"{self.base_url}/event_types/{event_uri.split('/')[-1]}",
                headers=self.headers
            )
            
            if response.status_code == 200:
                return response.json().get("resource", {}).get("scheduling_url", "")
        except Exception as e:
            logger.error(f"Error getting scheduling URL: {e}")
        
        return ""
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test Calendly API connection
        
        Returns:
            Connection test results
        """
        if not self.is_available():
            return {
                "success": False,
                "error": "Calendly not configured"
            }
        
        try:
            user_info = self.get_user_info()
            
            if user_info.get("success"):
                event_types = self.get_event_types()
                
                return {
                    "success": True,
                    "message": "Calendly connection successful",
                    "user": user_info.get("data", {}).get("resource", {}).get("name"),
                    "event_types_count": len(event_types.get("event_types", []))
                }
            else:
                return user_info
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Calendly connection test failed: {str(e)}"
            }


# Global instance
calendly_service = CalendlyService()
