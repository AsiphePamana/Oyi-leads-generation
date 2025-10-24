"""
Tests for Notifications API
"""

import pytest
from app.services.notification_helper_service import NotificationHelperService


class TestNotificationHelperService:
    """Test suite for NotificationHelperService"""
    
    def test_create_notification(self, db_session, test_user):
        """Test creating a notification"""
        notification = NotificationHelperService.create_notification(
            db=db_session,
            user_id=test_user.id,
            type="test_notification",
            title="Test Title",
            message="Test message"
        )
        
        assert notification.id is not None
        assert notification.user_id == test_user.id
        assert notification.title == "Test Title"
        assert notification.is_read == False
    
    def test_get_unread_count(self, db_session, test_user):
        """Test getting unread count"""
        # Create notifications
        NotificationHelperService.create_notification(
            db=db_session,
            user_id=test_user.id,
            type="test",
            title="Test 1",
            message="Message 1"
        )
        
        NotificationHelperService.create_notification(
            db=db_session,
            user_id=test_user.id,
            type="test",
            title="Test 2",
            message="Message 2"
        )
        
        count = NotificationHelperService.get_unread_count(db_session, test_user.id)
        assert count == 2
    
    def test_notification_expiry(self, db_session, test_user):
        """Test notification with expiry"""
        notification = NotificationHelperService.create_notification(
            db=db_session,
            user_id=test_user.id,
            type="test",
            title="Expiring notification",
            message="This will expire",
            expires_in_hours=24
        )
        
        assert notification.expires_at is not None


# Fixtures
@pytest.fixture
def db_session():
    """Mock database session"""
    from unittest.mock import MagicMock
    return MagicMock()


@pytest.fixture
def test_user():
    """Mock user"""
    from unittest.mock import MagicMock
    user = MagicMock()
    user.id = 1
    user.email = "test@example.com"
    return user


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
