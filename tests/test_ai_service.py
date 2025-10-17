"""
Tests for AI service functionality
"""

import pytest
from app.services.ai_service import ai_service


@pytest.mark.skipif(not ai_service.is_available(), reason="AI service not configured")
def test_generate_email_content():
    """Test AI email generation"""
    result = ai_service.generate_email_content(
        lead_info={
            "name": "John Doe",
            "company": "Acme Corp",
            "job_title": "CEO"
        },
        campaign_type="cold_outreach",
        tone="professional"
    )
    
    assert result["success"] == True
    assert "subject" in result
    assert "html_content" in result


@pytest.mark.skipif(not ai_service.is_available(), reason="AI service not configured")
def test_analyze_email_response():
    """Test AI response analysis"""
    result = ai_service.analyze_email_response(
        email_content="Hi, I wanted to reach out...",
        response_content="Thanks for reaching out! I'm interested."
    )
    
    assert result["success"] == True
    assert "sentiment" in result
    assert "intent" in result


@pytest.mark.skipif(not ai_service.is_available(), reason="AI service not configured")
def test_calculate_lead_score():
    """Test AI lead scoring"""
    result = ai_service.calculate_lead_score(
        lead_data={
            "company": "Enterprise Corp",
            "job_title": "VP of Sales",
            "company_size": "1000+"
        },
        interaction_history=[
            {"type": "email_opened"},
            {"type": "link_clicked"}
        ]
    )
    
    assert result["success"] == True
    assert "score" in result
    assert 0 <= result["score"] <= 100


@pytest.mark.skipif(not ai_service.is_available(), reason="AI service not configured")
def test_optimize_campaign():
    """Test AI campaign optimization"""
    result = ai_service.optimize_campaign(
        campaign_data={"name": "Test Campaign"},
        performance_metrics={
            "open_rate": 15.5,
            "click_rate": 2.3
        }
    )
    
    assert result["success"] == True
    assert "optimizations" in result or "overall_score" in result


@pytest.mark.skipif(not ai_service.is_available(), reason="AI service not configured")
def test_generate_follow_up_email():
    """Test AI follow-up generation"""
    result = ai_service.generate_follow_up_email(
        original_email="Hi John, I wanted to...",
        days_since_sent=4,
        lead_info={"name": "John", "company": "Acme"},
        follow_up_number=1
    )
    
    assert result["success"] == True
    assert "subject" in result
    assert "html_content" in result


@pytest.mark.skipif(not ai_service.is_available(), reason="AI service not configured")
def test_extract_meeting_time():
    """Test AI meeting time extraction"""
    result = ai_service.extract_meeting_time(
        email_content="Let's meet next Tuesday at 2pm PST"
    )
    
    assert result["success"] == True
    assert "has_meeting_request" in result


@pytest.mark.skipif(not ai_service.is_available(), reason="AI service not configured")
def test_generate_subject_line_variations():
    """Test AI subject line variations"""
    result = ai_service.generate_subject_line_variations(
        original_subject="Introducing our new product",
        count=5
    )
    
    assert result["success"] == True
    assert "variations" in result


@pytest.mark.skipif(not ai_service.is_available(), reason="AI service not configured")
def test_detect_spam_risk():
    """Test AI spam detection"""
    result = ai_service.detect_spam_risk(
        email_content="Normal professional email content",
        subject_line="Professional subject"
    )
    
    assert result["success"] == True
    assert "spam_score" in result
    assert 0 <= result["spam_score"] <= 100


def test_ai_service_unavailable():
    """Test AI service when not configured"""
    # Temporarily disable AI
    original_client = ai_service.client
    ai_service.client = None
    
    result = ai_service.generate_email_content(
        lead_info={"name": "Test"},
        campaign_type="cold_outreach"
    )
    
    assert result["success"] == False
    assert "error" in result
    
    # Restore
    ai_service.client = original_client


def test_ai_rate_limiting():
    """Test AI rate limiting"""
    # Skip if AI not available
    if not ai_service.is_available():
        pytest.skip("AI service not configured")
    
    # Test rate limiting logic
    rate_check = ai_service.check_rate_limit(1)
    assert "allowed" in rate_check
