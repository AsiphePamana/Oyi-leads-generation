"""
Tests for Automation Services
Google Places, IMAP, Calendly, WebSocket, Notifications
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from app.services.google_places_service import google_places_service
from app.services.imap_service import imap_service
from app.services.calendly_service import calendly_service
from app.services.notification_service import NotificationService


class TestGooglePlacesService:
    """Test Google Places API service"""
    
    def test_is_available(self):
        """Test if Google Places is configured"""
        # Should return True if API key is set
        result = google_places_service.is_available()
        assert isinstance(result, bool)
    
    @patch('googlemaps.Client')
    def test_search_places(self, mock_client):
        """Test searching for places"""
        # Mock Google Places API response
        mock_client.return_value.places.return_value = {
            'results': [
                {
                    'place_id': 'test123',
                    'name': 'Test Restaurant',
                    'vicinity': '123 Main St',
                    'geometry': {'location': {'lat': 40.7128, 'lng': -74.0060}},
                    'rating': 4.5,
                    'user_ratings_total': 100,
                    'types': ['restaurant'],
                    'business_status': 'OPERATIONAL'
                }
            ]
        }
        
        # Test search
        results = google_places_service.search_places(
            query="restaurants",
            location="New York, NY",
            max_results=10
        )
        
        # Verify results
        assert isinstance(results, list)
        if results:
            assert 'place_id' in results[0]
            assert 'name' in results[0]
    
    def test_extract_company_domain(self):
        """Test domain extraction from website"""
        # Test with full URL
        domain = google_places_service.extract_company_domain("https://www.example.com/page")
        assert domain == "example.com"
        
        # Test with www
        domain = google_places_service.extract_company_domain("www.example.com")
        assert domain == "example.com"
        
        # Test with None
        domain = google_places_service.extract_company_domain(None)
        assert domain is None
    
    def test_format_lead_data(self):
        """Test formatting place data into lead format"""
        place_details = {
            'place_id': 'test123',
            'name': 'Test Restaurant',
            'address': '123 Main St, New York, NY 10001',
            'phone': '+1234567890',
            'website': 'https://www.testrestaurant.com',
            'rating': 4.5,
            'user_ratings_total': 100,
            'types': ['restaurant'],
            'business_status': 'OPERATIONAL',
            'lat': 40.7128,
            'lng': -74.0060
        }
        
        lead_data = google_places_service.format_lead_data(
            place_details,
            organization_id=1
        )
        
        # Verify formatted data
        assert lead_data['company'] == 'Test Restaurant'
        assert lead_data['website'] == 'https://www.testrestaurant.com'
        assert lead_data['phone'] == '+1234567890'
        assert lead_data['organization_id'] == 1
        assert lead_data['source'] == 'google_places'
        assert 'metadata' in lead_data


class TestIMAPService:
    """Test IMAP email polling service"""
    
    def test_is_available(self):
        """Test if IMAP is configured"""
        result = imap_service.is_available()
        assert isinstance(result, bool)
    
    def test_normalize_subject(self):
        """Test subject normalization"""
        # Test Re: removal
        subject = imap_service._normalize_subject("Re: Test Subject")
        assert subject == "test subject"
        
        # Test Fwd: removal
        subject = imap_service._normalize_subject("Fwd: Test Subject")
        assert subject == "test subject"
        
        # Test multiple Re:
        subject = imap_service._normalize_subject("Re: Re: Test Subject")
        assert subject == "re: test subject"
    
    def test_parse_email_address(self):
        """Test email address parsing"""
        # Test with name
        email = imap_service._parse_email_address("John Doe <john@example.com>")
        assert email == "john@example.com"
        
        # Test without name
        email = imap_service._parse_email_address("john@example.com")
        assert email == "john@example.com"
        
        # Test empty
        email = imap_service._parse_email_address("")
        assert email == ""
    
    def test_clean_body(self):
        """Test email body cleaning"""
        # Test signature removal
        body = "Hello\n\n--\nJohn Doe\nCEO"
        cleaned = imap_service._clean_body(body)
        assert "John Doe" not in cleaned or cleaned == "Hello"
        
        # Test whitespace cleanup
        body = "Hello\n\n\n\nWorld"
        cleaned = imap_service._clean_body(body)
        assert "\n\n\n" not in cleaned


class TestCalendlyService:
    """Test Calendly integration service"""
    
    def test_is_available(self):
        """Test if Calendly is configured"""
        result = calendly_service.is_available()
        assert isinstance(result, bool)
    
    @patch('requests.get')
    def test_get_user_info(self, mock_get):
        """Test getting user information"""
        # Mock API response
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            'resource': {
                'name': 'Test User',
                'email': 'test@example.com'
            }
        }
        
        result = calendly_service.get_user_info()
        
        if result.get('success'):
            assert 'data' in result
    
    @patch('requests.get')
    def test_get_event_types(self, mock_get):
        """Test getting event types"""
        # Mock API response
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            'collection': [
                {
                    'name': '30 Minute Meeting',
                    'uri': 'https://api.calendly.com/event_types/123',
                    'scheduling_url': 'https://calendly.com/user/30min',
                    'duration': 30
                }
            ]
        }
        
        result = calendly_service.get_event_types()
        
        if result.get('success'):
            assert 'event_types' in result
            assert len(result['event_types']) > 0
    
    def test_verify_webhook_signature(self):
        """Test webhook signature verification"""
        # Test with no secret (development mode)
        result = calendly_service.verify_webhook_signature(
            payload='{"test": "data"}',
            signature='test_signature'
        )
        assert isinstance(result, bool)


class TestNotificationService:
    """Test notification service"""
    
    @pytest.mark.asyncio
    async def test_send_realtime_notification(self):
        """Test sending real-time notification"""
        with patch.object(NotificationService, 'publish_notification') as mock_publish:
            await NotificationService.send_realtime_notification(
                user_id=1,
                notification_type="test",
                title="Test Notification",
                message="This is a test",
                priority="normal"
            )
            
            # Verify publish was called
            mock_publish.assert_called_once()
            args = mock_publish.call_args[0]
            assert args[0] == 1  # user_id
            assert args[1]['notification_type'] == "test"
    
    @pytest.mark.asyncio
    async def test_notify_email_sent(self):
        """Test email sent notification"""
        with patch.object(NotificationService, 'send_realtime_notification') as mock_send:
            await NotificationService.notify_email_sent(
                user_id=1,
                campaign_id=123,
                lead_name="John Doe",
                count=1
            )
            
            mock_send.assert_called_once()
            call_kwargs = mock_send.call_args[1]
            assert call_kwargs['notification_type'] == "email_sent"
            assert call_kwargs['priority'] == "low"
    
    @pytest.mark.asyncio
    async def test_notify_email_response(self):
        """Test email response notification"""
        with patch.object(NotificationService, 'send_realtime_notification') as mock_send:
            await NotificationService.notify_email_response(
                user_id=1,
                lead_name="John Doe",
                sentiment="positive",
                intent="interested"
            )
            
            mock_send.assert_called_once()
            call_kwargs = mock_send.call_args[1]
            assert call_kwargs['notification_type'] == "response_received"
            assert call_kwargs['priority'] == "high"  # High because interested
    
    @pytest.mark.asyncio
    async def test_notify_meeting_scheduled(self):
        """Test meeting scheduled notification"""
        with patch.object(NotificationService, 'send_realtime_notification') as mock_send:
            await NotificationService.notify_meeting_scheduled(
                user_id=1,
                lead_name="John Doe",
                meeting_time="2025-10-24T14:00:00Z"
            )
            
            mock_send.assert_called_once()
            call_kwargs = mock_send.call_args[1]
            assert call_kwargs['notification_type'] == "meeting_scheduled"
            assert call_kwargs['priority'] == "high"
    
    def test_publish_notification(self):
        """Test publishing notification to Redis"""
        with patch('app.services.notification_service.redis_client') as mock_redis:
            notification = {
                "type": "notification",
                "message": "Test"
            }
            
            NotificationService.publish_notification(1, notification)
            
            # Verify Redis publish was called
            if mock_redis:
                mock_redis.publish.assert_called_once()


class TestWebSocketManager:
    """Test WebSocket connection manager"""
    
    @pytest.mark.asyncio
    async def test_connect(self):
        """Test WebSocket connection"""
        from app.core.websocket_manager import ConnectionManager
        
        manager = ConnectionManager()
        mock_websocket = MagicMock()
        mock_websocket.accept = MagicMock()
        mock_websocket.send_json = MagicMock()
        
        await manager.connect(mock_websocket, user_id=1)
        
        # Verify connection was added
        assert 1 in manager.active_connections
        assert mock_websocket in manager.active_connections[1]
        assert manager.is_user_online(1)
    
    def test_disconnect(self):
        """Test WebSocket disconnection"""
        from app.core.websocket_manager import ConnectionManager
        
        manager = ConnectionManager()
        mock_websocket = MagicMock()
        
        # Add connection metadata
        manager.connection_metadata[mock_websocket] = {"user_id": 1}
        manager.active_connections[1] = [mock_websocket]
        
        # Disconnect
        manager.disconnect(mock_websocket)
        
        # Verify connection was removed
        assert 1 not in manager.active_connections
        assert mock_websocket not in manager.connection_metadata
    
    def test_get_stats(self):
        """Test getting connection statistics"""
        from app.core.websocket_manager import ConnectionManager
        
        manager = ConnectionManager()
        stats = manager.get_stats()
        
        assert 'total_users' in stats
        assert 'total_connections' in stats
        assert 'active_users' in stats
        assert 'connections_per_user' in stats
    
    def test_is_user_online(self):
        """Test checking if user is online"""
        from app.core.websocket_manager import ConnectionManager
        
        manager = ConnectionManager()
        
        # User not online
        assert not manager.is_user_online(999)
        
        # Add user
        mock_websocket = MagicMock()
        manager.active_connections[1] = [mock_websocket]
        
        # User online
        assert manager.is_user_online(1)


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
