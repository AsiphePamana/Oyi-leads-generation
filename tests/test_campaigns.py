"""
Tests for campaign endpoints and functionality
"""

import pytest
from fastapi import status
from datetime import datetime, timedelta
from app.models.campaign import Campaign, CampaignStatus, CampaignType
from app.models.email_template import EmailTemplate


def test_create_campaign(client, auth_headers, test_user, test_organization, db):
    """Test creating a new campaign"""
    # Create a template first
    template = EmailTemplate(
        name="Test Template",
        subject="Test Subject",
        html_content="<p>Test content</p>",
        text_content="Test content",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    response = client.post(
        "/api/v1/campaigns/",
        headers=auth_headers,
        json={
            "name": "Test Campaign",
            "campaign_type": "one_time",
            "email_template_id": template.id,
            "organization_id": test_organization.id,
            "send_immediately": True,
            "lead_filters": '{"status": "new"}'
        }
    )
    
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_201_CREATED]
    data = response.json()
    assert data["name"] == "Test Campaign"


def test_get_campaigns(client, auth_headers, test_user, test_organization, db):
    """Test getting list of campaigns"""
    # Create a template first
    template = EmailTemplate(
        name="Test Template",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    # Create test campaigns
    for i in range(3):
        campaign = Campaign(
            name=f"Campaign {i}",
            campaign_type=CampaignType.ONE_TIME,
            status=CampaignStatus.DRAFT,
            organization_id=test_organization.id,
            created_by_id=test_user.id,
            email_template_id=template.id
        )
        db.add(campaign)
    db.commit()
    
    response = client.get(
        f"/api/v1/campaigns/?organization_id={test_organization.id}",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "campaigns" in data or isinstance(data, list)


def test_get_campaign_by_id(client, auth_headers, test_user, test_organization, db):
    """Test getting a specific campaign"""
    # Create a template first
    template = EmailTemplate(
        name="Test Template",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    campaign = Campaign(
        name="Test Campaign",
        campaign_type=CampaignType.ONE_TIME,
        status=CampaignStatus.DRAFT,
        organization_id=test_organization.id,
        created_by_id=test_user.id,
        email_template_id=template.id
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    response = client.get(
        f"/api/v1/campaigns/{campaign.id}",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == campaign.id
    assert data["name"] == "Test Campaign"


def test_update_campaign(client, auth_headers, test_user, test_organization, db):
    """Test updating a campaign"""
    # Create a template first
    template = EmailTemplate(
        name="Test Template",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    campaign = Campaign(
        name="Old Name",
        campaign_type=CampaignType.ONE_TIME,
        status=CampaignStatus.DRAFT,
        organization_id=test_organization.id,
        created_by_id=test_user.id,
        email_template_id=template.id
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    response = client.put(
        f"/api/v1/campaigns/{campaign.id}",
        headers=auth_headers,
        json={
            "name": "New Name",
            "status": "scheduled"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "New Name"


def test_delete_campaign(client, auth_headers, test_user, test_organization, db):
    """Test deleting a campaign"""
    # Create a template first
    template = EmailTemplate(
        name="Test Template",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    campaign = Campaign(
        name="To Delete",
        campaign_type=CampaignType.ONE_TIME,
        status=CampaignStatus.DRAFT,
        organization_id=test_organization.id,
        created_by_id=test_user.id,
        email_template_id=template.id
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    response = client.delete(
        f"/api/v1/campaigns/{campaign.id}",
        headers=auth_headers
    )
    
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]


def test_schedule_campaign(client, auth_headers, test_user, test_organization, db):
    """Test scheduling a campaign"""
    # Create a template first
    template = EmailTemplate(
        name="Test Template",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    campaign = Campaign(
        name="Test Campaign",
        campaign_type=CampaignType.ONE_TIME,
        status=CampaignStatus.DRAFT,
        organization_id=test_organization.id,
        created_by_id=test_user.id,
        email_template_id=template.id
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    scheduled_time = datetime.utcnow() + timedelta(hours=1)
    
    response = client.post(
        f"/api/v1/campaigns/{campaign.id}/actions",
        headers=auth_headers,
        json={
            "action": "start"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK


def test_pause_campaign(client, auth_headers, test_user, test_organization, db):
    """Test pausing a campaign"""
    # Create a template first
    template = EmailTemplate(
        name="Test Template",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    campaign = Campaign(
        name="Test Campaign",
        campaign_type=CampaignType.ONE_TIME,
        status=CampaignStatus.RUNNING,
        organization_id=test_organization.id,
        created_by_id=test_user.id,
        email_template_id=template.id
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    response = client.post(
        f"/api/v1/campaigns/{campaign.id}/actions",
        headers=auth_headers,
        json={
            "action": "pause"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK


def test_resume_campaign(client, auth_headers, test_user, test_organization, db):
    """Test resuming a campaign"""
    # Create a template first
    template = EmailTemplate(
        name="Test Template",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    campaign = Campaign(
        name="Test Campaign",
        campaign_type=CampaignType.ONE_TIME,
        status=CampaignStatus.PAUSED,
        organization_id=test_organization.id,
        created_by_id=test_user.id,
        email_template_id=template.id
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    response = client.post(
        f"/api/v1/campaigns/{campaign.id}/actions",
        headers=auth_headers,
        json={
            "action": "resume"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK


def test_get_campaign_statistics(client, auth_headers, test_user, test_organization, db):
    """Test getting campaign statistics"""
    # Create a template first
    template = EmailTemplate(
        name="Test Template",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    campaign = Campaign(
        name="Test Campaign",
        campaign_type=CampaignType.ONE_TIME,
        status=CampaignStatus.COMPLETED,
        organization_id=test_organization.id,
        created_by_id=test_user.id,
        email_template_id=template.id,
        emails_sent=100,
        emails_opened=50,
        emails_clicked=10
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    response = client.get(
        f"/api/v1/campaigns/{campaign.id}/stats",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "emails_sent" in data or "sent" in str(data).lower()


def test_filter_campaigns_by_status(client, auth_headers, test_user, test_organization, db):
    """Test filtering campaigns by status"""
    # Create a template first
    template = EmailTemplate(
        name="Test Template",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    # Create campaigns with different statuses
    campaign1 = Campaign(
        name="Draft Campaign",
        campaign_type=CampaignType.ONE_TIME,
        status=CampaignStatus.DRAFT,
        organization_id=test_organization.id,
        created_by_id=test_user.id,
        email_template_id=template.id
    )
    campaign2 = Campaign(
        name="Sent Campaign",
        campaign_type=CampaignType.ONE_TIME,
        status=CampaignStatus.COMPLETED,
        organization_id=test_organization.id,
        created_by_id=test_user.id,
        email_template_id=template.id
    )
    db.add_all([campaign1, campaign2])
    db.commit()
    
    response = client.get(
        f"/api/v1/campaigns/?organization_id={test_organization.id}&status=draft",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
