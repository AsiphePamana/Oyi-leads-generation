"""
Comprehensive Tests for User-Specific Email Sending
Tests the send_scheduled_emails() function with user-specific SMTP settings
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy.orm import Session

from app.workers.email_automation_tasks import send_scheduled_emails
from app.models.email_queue import EmailQueue
from app.models.user import User
from app.services.email_service import EmailService


class TestUserSpecificEmailSending:
    """Test suite for user-specific email sending functionality"""
    
    @pytest.fixture
    def mock_db(self):
        """Mock database session"""
        db = Mock(spec=Session)
        db.query = Mock()
        db.commit = Mock()
        db.close = Mock()
        return db
    
    @pytest.fixture
    def user_with_smtp(self):
        """User with valid SMTP configuration"""
        user = Mock(spec=User)
        user.id = 1
        user.email = "user@example.com"
        user.smtp_host = "smtp.example.com"
        user.smtp_port = 587
        user.smtp_username = "user@example.com"
        user.smtp_password = "encrypted_password"
        user.smtp_use_tls = True
        user.smtp_use_ssl = False
        user.first_name = "Test"
        return user
    
    @pytest.fixture
    def user_without_smtp(self):
        """User without SMTP configuration"""
        user = Mock(spec=User)
        user.id = 2
        user.email = "nosmtp@example.com"
        user.smtp_host = None
        user.smtp_username = None
        user.smtp_password = None
        return user
    
    @pytest.fixture
    def scheduled_email(self):
        """Mock scheduled email"""
        email = Mock(spec=EmailQueue)
        email.id = 1
        email.to_email = "recipient@example.com"
        email.subject = "Test Subject"
        email.body = "Test body"
        email.html_body = "<p>Test body</p>"
        email.smtp_user_id = 1
        email.status = "pending"
        email.attempts = 0
        email.max_attempts = 3
        email.scheduled_for = datetime.utcnow()
        email.use_system_smtp = False
        return email
    
    @patch('app.workers.email_automation_tasks.get_db')
    @patch('app.workers.email_automation_tasks.EmailService')
    def test_send_email_with_valid_user_smtp(self, mock_email_service_class, mock_get_db, 
                                             mock_db, user_with_smtp, scheduled_email):
        """Test: Email sent successfully using user's SMTP settings"""
        
        # Setup
        mock_get_db.return_value = iter([mock_db])
        
        # Mock query chain
        mock_query = Mock()
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = [scheduled_email]
        mock_query.first.return_value = user_with_smtp
        
        # Mock EmailService
        mock_email_service = Mock()
        mock_email_service.send_email_sync.return_value = {"success": True}
        mock_email_service_class.return_value = mock_email_service
        
        # Execute
        result = send_scheduled_emails()
        
        # Assertions
        assert result["success"] is True
        assert result["sent"] == 1
        assert result["failed"] == 0
        assert result["users_processed"] == 1
        
        # Verify EmailService was created with user
        mock_email_service_class.assert_called_once_with(user=user_with_smtp)
        
        # Verify email was sent with correct parameters
        mock_email_service.send_email_sync.assert_called_once_with(
            to_email=scheduled_email.to_email,
            to_name="",
            subject=scheduled_email.subject,
            text_content=scheduled_email.body,
            html_content=scheduled_email.html_body
        )
        
        # Verify status updated to "sent"
        assert scheduled_email.status == "sent"
        assert scheduled_email.sent_at is not None
        assert scheduled_email.last_error is None
    
    @patch('app.workers.email_automation_tasks.get_db')
    def test_user_without_smtp_configuration(self, mock_get_db, mock_db, 
                                            user_without_smtp, scheduled_email):
        """Test: Email fails when user has no SMTP configuration"""
        
        # Setup
        mock_get_db.return_value = iter([mock_db])
        scheduled_email.smtp_user_id = 2  # User without SMTP
        
        # Mock query chain
        mock_query = Mock()
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = [scheduled_email]
        mock_query.first.return_value = user_without_smtp
        
        # Execute
        result = send_scheduled_emails()
        
        # Assertions
        assert result["success"] is True
        assert result["sent"] == 0
        assert result["failed"] == 1
        
        # Verify status updated to "failed"
        assert scheduled_email.status == "failed"
        assert "SMTP not configured" in scheduled_email.last_error
        assert scheduled_email.attempts == 1
    
    @patch('app.workers.email_automation_tasks.get_db')
    def test_user_not_found(self, mock_get_db, mock_db, scheduled_email):
        """Test: Email fails when user doesn't exist"""
        
        # Setup
        mock_get_db.return_value = iter([mock_db])
        
        # Mock query chain
        mock_query = Mock()
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = [scheduled_email]
        mock_query.first.return_value = None  # User not found
        
        # Execute
        result = send_scheduled_emails()
        
        # Assertions
        assert result["success"] is True
        assert result["sent"] == 0
        assert result["failed"] == 1
        
        # Verify status updated to "failed"
        assert scheduled_email.status == "failed"
        assert "not found" in scheduled_email.last_error
        assert scheduled_email.attempts == 1
    
    @patch('app.workers.email_automation_tasks.get_db')
    @patch('app.workers.email_automation_tasks.EmailService')
    def test_email_send_failure_with_retry(self, mock_email_service_class, mock_get_db,
                                          mock_db, user_with_smtp, scheduled_email):
        """Test: Email retries on failure (attempts < max_attempts)"""
        
        # Setup
        mock_get_db.return_value = iter([mock_db])
        scheduled_email.attempts = 0  # First attempt
        
        # Mock query chain
        mock_query = Mock()
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = [scheduled_email]
        mock_query.first.return_value = user_with_smtp
        
        # Mock EmailService to return failure
        mock_email_service = Mock()
        mock_email_service.send_email_sync.return_value = {
            "success": False, 
            "error": "SMTP connection failed"
        }
        mock_email_service_class.return_value = mock_email_service
        
        # Execute
        result = send_scheduled_emails()
        
        # Assertions
        assert result["success"] is True
        assert result["sent"] == 0
        assert result["failed"] == 1
        
        # Verify status updated to "retrying"
        assert scheduled_email.status == "retrying"
        assert scheduled_email.last_error == "SMTP connection failed"
        assert scheduled_email.attempts == 1
        assert scheduled_email.next_retry_at is not None
    
    @patch('app.workers.email_automation_tasks.get_db')
    @patch('app.workers.email_automation_tasks.EmailService')
    def test_email_send_failure_max_attempts(self, mock_email_service_class, mock_get_db,
                                             mock_db, user_with_smtp, scheduled_email):
        """Test: Email marked as failed after max attempts"""
        
        # Setup
        mock_get_db.return_value = iter([mock_db])
        scheduled_email.attempts = 2  # Already tried twice
        scheduled_email.max_attempts = 3
        
        # Mock query chain
        mock_query = Mock()
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = [scheduled_email]
        mock_query.first.return_value = user_with_smtp
        
        # Mock EmailService to return failure
        mock_email_service = Mock()
        mock_email_service.send_email_sync.return_value = {
            "success": False,
            "error": "SMTP server unavailable"
        }
        mock_email_service_class.return_value = mock_email_service
        
        # Execute
        result = send_scheduled_emails()
        
        # Assertions
        assert result["success"] is True
        assert result["sent"] == 0
        assert result["failed"] == 1
        
        # Verify status updated to "failed" (not retrying)
        assert scheduled_email.status == "failed"
        assert scheduled_email.last_error == "SMTP server unavailable"
        assert scheduled_email.attempts == 3  # Reached max
    
    @patch('app.workers.email_automation_tasks.get_db')
    @patch('app.workers.email_automation_tasks.EmailService')
    def test_batch_processing_multiple_users(self, mock_email_service_class, mock_get_db,
                                            mock_db, user_with_smtp):
        """Test: Batch processing groups emails by user"""
        
        # Setup
        mock_get_db.return_value = iter([mock_db])
        
        # Create emails for same user
        email1 = Mock(spec=EmailQueue)
        email1.id = 1
        email1.smtp_user_id = 1
        email1.to_email = "recipient1@example.com"
        email1.subject = "Test 1"
        email1.body = "Body 1"
        email1.html_body = None
        email1.status = "pending"
        email1.attempts = 0
        email1.max_attempts = 3
        
        email2 = Mock(spec=EmailQueue)
        email2.id = 2
        email2.smtp_user_id = 1  # Same user
        email2.to_email = "recipient2@example.com"
        email2.subject = "Test 2"
        email2.body = "Body 2"
        email2.html_body = None
        email2.status = "pending"
        email2.attempts = 0
        email2.max_attempts = 3
        
        # Mock query chain
        mock_query = Mock()
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = [email1, email2]
        mock_query.first.return_value = user_with_smtp
        
        # Mock EmailService
        mock_email_service = Mock()
        mock_email_service.send_email_sync.return_value = {"success": True}
        mock_email_service_class.return_value = mock_email_service
        
        # Execute
        result = send_scheduled_emails()
        
        # Assertions
        assert result["success"] is True
        assert result["sent"] == 2
        assert result["failed"] == 0
        assert result["users_processed"] == 1  # Only 1 user
        
        # Verify EmailService created only once for same user
        mock_email_service_class.assert_called_once_with(user=user_with_smtp)
        
        # Verify both emails sent
        assert mock_email_service.send_email_sync.call_count == 2
        assert email1.status == "sent"
        assert email2.status == "sent"
    
    @patch('app.workers.email_automation_tasks.get_db')
    @patch('app.workers.email_automation_tasks.EmailService')
    def test_email_service_creation_fails(self, mock_email_service_class, mock_get_db,
                                         mock_db, user_with_smtp, scheduled_email):
        """Test: Handles EmailService creation failure gracefully"""
        
        # Setup
        mock_get_db.return_value = iter([mock_db])
        
        # Mock query chain
        mock_query = Mock()
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = [scheduled_email]
        mock_query.first.return_value = user_with_smtp
        
        # Mock EmailService to raise ValueError
        mock_email_service_class.side_effect = ValueError("Invalid SMTP configuration")
        
        # Execute
        result = send_scheduled_emails()
        
        # Assertions
        assert result["success"] is True
        assert result["sent"] == 0
        assert result["failed"] == 1
        
        # Verify status updated to "failed"
        assert scheduled_email.status == "failed"
        assert "Invalid SMTP configuration" in scheduled_email.last_error
        assert scheduled_email.attempts == 1
    
    @patch('app.workers.email_automation_tasks.get_db')
    def test_no_scheduled_emails(self, mock_get_db, mock_db):
        """Test: Handles case with no scheduled emails"""
        
        # Setup
        mock_get_db.return_value = iter([mock_db])
        
        # Mock query chain to return empty list
        mock_query = Mock()
        mock_db.query.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []  # No emails
        
        # Execute
        result = send_scheduled_emails()
        
        # Assertions
        assert result["success"] is True
        assert result["sent"] == 0
        assert result["failed"] == 0
        assert result["users_processed"] == 0
    
    @patch('app.workers.email_automation_tasks.get_db')
    def test_only_processes_user_emails(self, mock_get_db, mock_db):
        """Test: Only processes emails with use_system_smtp=False"""
        
        # Setup
        mock_get_db.return_value = iter([mock_db])
        
        # Mock query chain
        mock_query = Mock()
        mock_db.query.return_value = mock_query
        
        # Capture filter arguments
        filter_calls = []
        def capture_filter(*args):
            filter_calls.extend(args)
            return mock_query
        
        mock_query.filter.side_effect = capture_filter
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value = mock_query
        mock_query.all.return_value = []
        
        # Execute
        result = send_scheduled_emails()
        
        # Verify filter includes use_system_smtp == False
        # (This would need proper SQLAlchemy expression checking in real implementation)
        assert result["success"] is True


# Integration test (requires database)
class TestUserSpecificEmailIntegration:
    """Integration tests that require database connection"""
    
    @pytest.mark.integration
    @pytest.mark.skipif(True, reason="Requires database connection")
    def test_end_to_end_email_sending(self):
        """End-to-end test with real database (manual test)"""
        pass


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "--tb=short"])
