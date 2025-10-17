"""
Tests for leads endpoints
"""

import pytest
from fastapi import status
from app.models.lead import Lead, LeadStatus


def test_create_lead(client, auth_headers, test_user, test_organization):
    """Test creating a new lead"""
    response = client.post(
        "/api/v1/leads/",
        headers=auth_headers,
        json={
            "organization_id": test_organization.id,
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@testcompany.com",
            "phone": "+1234567890",
            "company": "Test Company",
            "status": "new"
        }
    )
    
    # Accept 201 or 200 for successful creation
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_201_CREATED]
    data = response.json()
    assert data["email"] == "john@testcompany.com"


def test_get_leads(client, auth_headers, test_user, test_organization, db):
    """Test getting list of leads"""
    # Create test leads
    for i in range(3):
        lead = Lead(
            organization_id=test_organization.id,
            created_by_user_id=test_user.id,
            first_name=f"Contact{i}",
            last_name="User",
            company=f"Company {i}",
            email=f"contact{i}@company.com",
            status=LeadStatus.NEW
        )
        db.add(lead)
    db.commit()
    
    response = client.get(
        "/api/v1/leads/",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "leads" in data
    assert len(data["leads"]) == 3


def test_get_lead_by_id(client, auth_headers, test_user, test_organization, db):
    """Test getting a specific lead"""
    lead = Lead(
        organization_id=test_organization.id,
        created_by_user_id=test_user.id,
        first_name="Test",
        last_name="User",
        company="Test Company",
        email="test@company.com",
        status=LeadStatus.NEW
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    
    response = client.get(
        f"/api/v1/leads/{lead.id}",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == lead.id
    assert data["company"] == "Test Company"


def test_update_lead(client, auth_headers, test_user, test_organization, db):
    """Test updating a lead"""
    lead = Lead(
        organization_id=test_organization.id,
        created_by_user_id=test_user.id,
        first_name="Old",
        last_name="Name",
        company="Old Company",
        email="test@company.com",
        status=LeadStatus.NEW
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    
    response = client.put(
        f"/api/v1/leads/{lead.id}",
        headers=auth_headers,
        json={
            "first_name": "New",
            "last_name": "Name",
            "company": "New Company",
            "status": "contacted"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["first_name"] == "New"
    assert data["status"] == "contacted"


def test_delete_lead(client, auth_headers, test_user, test_organization, db):
    """Test deleting a lead"""
    lead = Lead(
        organization_id=test_organization.id,
        created_by_user_id=test_user.id,
        first_name="To",
        last_name="Delete",
        company="Delete Company",
        email="delete@company.com",
        status=LeadStatus.NEW
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    
    response = client.delete(
        f"/api/v1/leads/{lead.id}",
        headers=auth_headers
    )
    
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]
    
    # Verify lead is soft deleted (marked as inactive)
    deleted_lead = db.query(Lead).filter(Lead.id == lead.id).first()
    assert deleted_lead is not None
    assert deleted_lead.is_active == False


def test_filter_leads_by_status(client, auth_headers, test_user, test_organization, db):
    """Test filtering leads by status"""
    # Create leads with different statuses
    lead1 = Lead(
        organization_id=test_organization.id,
        created_by_user_id=test_user.id,
        first_name="New",
        last_name="Lead",
        company="New Company",
        email="new@company.com",
        status=LeadStatus.NEW
    )
    lead2 = Lead(
        organization_id=test_organization.id,
        created_by_user_id=test_user.id,
        first_name="Contacted",
        last_name="Lead",
        company="Contacted Company",
        email="contacted@company.com",
        status=LeadStatus.CONTACTED
    )
    db.add_all([lead1, lead2])
    db.commit()
    
    response = client.get(
        "/api/v1/leads/?status=new",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["leads"]) == 1
    assert data["leads"][0]["status"] == "new"


def test_unauthorized_lead_access(client, test_organization, db):
    """Test accessing leads without authentication"""
    response = client.get("/api/v1/leads/")
    
    # Should return 401 or 403 for unauthorized access
    assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]
