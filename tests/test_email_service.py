"""
Tests for email service functionality
"""

import pytest
from app.services.email_service import email_service


def test_validate_email_config():
    """Test email configuration validation"""
    is_valid = email_service.validate_email_config()
    assert isinstance(is_valid, bool)


def test_render_template_content():
    """Test template rendering"""
    template = "Hello {{name}}, welcome to {{company}}!"
    variables = {"name": "John", "company": "Acme Corp"}
    
    result = email_service.render_template_content(template, variables)
    
    assert "John" in result
    assert "Acme Corp" in result


def test_prepare_email_variables(test_user, test_organization, db):
    """Test email variable preparation"""
    from app.models.lead import Lead, LeadStatus
    from app.models.email_send import EmailSend
    
    lead = Lead(
        organization_id=test_organization.id,
        created_by_user_id=test_user.id,
        first_name="John",
        last_name="Doe",
        email="john@test.com",
        company="Test Corp",
        status=LeadStatus.NEW
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    
    email_send = EmailSend(
        campaign_id=1,
        lead_id=lead.id,
        recipient_email=lead.email,
        subject="Test",
        tracking_id="test123"
    )
    
    variables = email_service.prepare_email_variables(
        lead, test_user, test_organization, email_send
    )
    
    assert variables["first_name"] == "John"
    assert variables["last_name"] == "Doe"
    assert variables["company"] == "Test Corp"


def test_add_tracking_pixel():
    """Test tracking pixel addition"""
    html_content = "<html><body><p>Test</p></body></html>"
    tracking_id = "test123"
    
    result = email_service.add_tracking_pixel(html_content, tracking_id)
    
    assert tracking_id in result
    assert "img" in result.lower()


def test_wrap_links_with_tracking():
    """Test link tracking wrapper"""
    html_content = '<a href="https://example.com">Click here</a>'
    tracking_id = "test123"
    
    result = email_service.wrap_links_with_tracking(html_content, tracking_id)
    
    assert tracking_id in result
    assert "email-tracking/click" in result


def test_prepare_tracked_email():
    """Test complete email tracking preparation"""
    html_content = '<html><body><a href="https://example.com">Link</a></body></html>'
    tracking_id = "test123"
    
    tracked_html, text = email_service.prepare_tracked_email(
        html_content, "Plain text", tracking_id
    )
    
    assert tracking_id in tracked_html
    assert "img" in tracked_html.lower()


def test_generate_unsubscribe_link():
    """Test unsubscribe link generation"""
    tracking_id = "test123"
    
    link = email_service.generate_unsubscribe_link(tracking_id)
    
    assert tracking_id in link
    assert "unsubscribe" in link


def test_add_unsubscribe_footer():
    """Test unsubscribe footer addition"""
    html_content = "<html><body><p>Test</p></body></html>"
    tracking_id = "test123"
    
    result = email_service.add_unsubscribe_footer(html_content, tracking_id)
    
    assert "unsubscribe" in result.lower()
    assert tracking_id in result


def test_test_email_connection():
    """Test email connection testing"""
    result = email_service.test_email_connection()
    
    assert "success" in result
    assert isinstance(result["success"], bool)
