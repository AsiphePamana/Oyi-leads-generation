"""
Integration Tests for Phases 1-6
Comprehensive test suite to verify all implementations
"""

import pytest
from datetime import datetime, timezone
from app.services.token_service import TokenService
from app.services.notification_helper_service import NotificationHelperService


class TestPhase1Database:
    """Test Phase 1: Database Models"""
    
    def test_notification_model_import(self):
        """Test that Notification model exists and imports correctly"""
        from app.models.notification import Notification
        assert Notification is not None
    
    def test_email_queue_model_import(self):
        """Test that EmailQueue model exists"""
        from app.models.email_queue import EmailQueue
        assert EmailQueue is not None
    
    def test_package_request_audit_model_import(self):
        """Test that PackageRequestAuditLog model exists"""
        from app.models.package_request_audit import PackageRequestAuditLog
        assert PackageRequestAuditLog is not None
    
    def test_package_request_enhanced_fields(self):
        """Test that PackageRequest has new fields"""
        from app.models.package_request import PackageRequest
        
        # Check that model has new token fields
        assert hasattr(PackageRequest, 'approval_token')
        assert hasattr(PackageRequest, 'token_expires_at')
        assert hasattr(PackageRequest, 'request_ip')
        assert hasattr(PackageRequest, 'rejection_reason')


class TestPhase2TokenService:
    """Test Phase 2: Token Service"""
    
    def test_token_generation(self):
        """Test token generation"""
        request_id = 123
        token, expiry = TokenService.generate_approval_token(request_id)
        
        assert isinstance(token, str)
        assert len(token) > 50
        assert '.' in token  # Should have dot separators
        assert expiry > datetime.now(timezone.utc)
    
    def test_token_validation_success(self):
        """Test valid token passes validation"""
        request_id = 456
        token, _ = TokenService.generate_approval_token(request_id)
        
        is_valid, message = TokenService.validate_token(token, request_id)
        assert is_valid is True
        assert message == "Valid"
    
    def test_token_validation_wrong_id(self):
        """Test token validation fails with wrong request ID"""
        request_id = 789
        token, _ = TokenService.generate_approval_token(request_id)
        
        is_valid, message = TokenService.validate_token(token, 999)
        assert is_valid is False
        assert "doesn't match" in message.lower()
    
    def test_token_tampering_detection(self):
        """Test tampered token is detected"""
        request_id = 111
        token, _ = TokenService.generate_approval_token(request_id)
        
        # Tamper with token
        tampered = token[:-1] + 'X'
        is_valid, message = TokenService.validate_token(tampered, request_id)
        
        assert is_valid is False
        assert "signature" in message.lower() or "tampered" in message.lower()


class TestPhase3EmailService:
    """Test Phase 3: Enhanced Email Service"""
    
    def test_email_service_import(self):
        """Test that EnhancedEmailService exists"""
        from app.services.enhanced_email_service import EnhancedEmailService
        assert EnhancedEmailService is not None
    
    def test_email_service_has_methods(self):
        """Test that email service has required methods"""
        from app.services.enhanced_email_service import EnhancedEmailService
        
        assert hasattr(EnhancedEmailService, 'send_with_user_smtp')
        assert hasattr(EnhancedEmailService, 'send_with_system_smtp')
        assert hasattr(EnhancedEmailService, 'queue_email')
        assert hasattr(EnhancedEmailService, 'process_email_queue')


class TestPhase4WorkflowService:
    """Test Phase 4: Workflow Service"""
    
    def test_workflow_service_import(self):
        """Test that workflow service exists"""
        from app.services.package_request_workflow_service import PackageRequestWorkflowService
        assert PackageRequestWorkflowService is not None
    
    def test_workflow_has_create_request(self):
        """Test that create_request method exists"""
        from app.services.package_request_workflow_service import PackageRequestWorkflowService
        assert hasattr(PackageRequestWorkflowService, 'create_request')
    
    def test_workflow_has_approve_decline(self):
        """Test that approve/decline methods exist"""
        from app.services.package_request_workflow_service import PackageRequestWorkflowService
        assert hasattr(PackageRequestWorkflowService, 'approve_request')
        assert hasattr(PackageRequestWorkflowService, 'decline_request')


class TestPhase5ApproveDecline:
    """Test Phase 5: Approve/Decline Endpoints"""
    
    def test_api_endpoints_exist(self):
        """Test that API module exists"""
        from app.api.v1 import package_requests
        assert package_requests is not None
    
    def test_approve_via_token_route_exists(self):
        """Test approve via token endpoint exists"""
        from app.api.v1.package_requests import approve_via_token
        assert approve_via_token is not None
    
    def test_decline_via_token_route_exists(self):
        """Test decline via token endpoint exists"""
        from app.api.v1.package_requests import decline_via_token
        assert decline_via_token is not None


class TestPhase6NotificationsAPI:
    """Test Phase 6: Notifications API"""
    
    def test_notifications_api_import(self):
        """Test that notifications API exists"""
        from app.api.v1 import notifications
        assert notifications is not None
    
    def test_notification_helper_service(self):
        """Test NotificationHelperService exists"""
        from app.services.notification_helper_service import NotificationHelperService
        assert NotificationHelperService is not None
    
    def test_helper_has_methods(self):
        """Test helper service has required methods"""
        from app.services.notification_helper_service import NotificationHelperService
        
        assert hasattr(NotificationHelperService, 'create_notification')
        assert hasattr(NotificationHelperService, 'notify_all_super_admins')
        assert hasattr(NotificationHelperService, 'get_unread_count')
        assert hasattr(NotificationHelperService, 'mark_related_notifications_read')


class TestEmailTemplates:
    """Test Email Templates"""
    
    def test_email_templates_exist(self):
        """Test that email templates module exists"""
        from app.templates import package_request_emails
        assert package_request_emails is not None
    
    def test_user_acknowledgment_template(self):
        """Test user acknowledgment template"""
        from app.templates.package_request_emails import user_acknowledgment_html
        
        html = user_acknowledgment_html(
            user_name="John",
            package_name="Premium",
            price=99.99,
            request_id=1,
            timestamp="2025-10-24"
        )
        
        assert "John" in html
        assert "Premium" in html
        assert "99.99" in html
    
    def test_admin_notification_template(self):
        """Test admin notification template"""
        from app.templates.package_request_emails import admin_notification_html
        
        html = admin_notification_html(
            admin_name="Admin",
            user_name="John Doe",
            user_email="john@example.com",
            company="Test Co",
            package_name="Premium",
            price=99.99,
            request_id=1,
            timestamp="2025-10-24",
            approve_url="http://test.com/approve",
            decline_url="http://test.com/decline",
            dashboard_url="http://test.com/dashboard"
        )
        
        assert "Admin" in html
        assert "John Doe" in html
        assert "approve" in html.lower()


class TestIntegrationScenario:
    """Test Complete Integration Scenario"""
    
    def test_complete_workflow_components(self):
        """Test that all components exist for complete workflow"""
        # Phase 1: Models
        from app.models.notification import Notification
        from app.models.email_queue import EmailQueue
        from app.models.package_request_audit import PackageRequestAuditLog
        
        # Phase 2: Token Service
        from app.services.token_service import TokenService
        
        # Phase 3: Email Service
        from app.services.enhanced_email_service import EnhancedEmailService
        
        # Phase 4: Workflow Service
        from app.services.package_request_workflow_service import PackageRequestWorkflowService
        
        # Phase 6: Notification Helper
        from app.services.notification_helper_service import NotificationHelperService
        
        # All imports successful
        assert True
    
    def test_token_lifecycle(self):
        """Test complete token lifecycle"""
        # 1. Generate token
        request_id = 999
        token, expiry = TokenService.generate_approval_token(request_id)
        
        # 2. Token should be valid
        is_valid, msg = TokenService.validate_token(token, request_id)
        assert is_valid is True
        
        # 3. Token should not be expired
        is_expired = TokenService.is_token_expired(token)
        assert is_expired is False
        
        # 4. Token age should be very small
        success, age_hours = TokenService.get_token_age(token)
        assert success is True
        assert age_hours < 0.001  # Less than 1 second


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
