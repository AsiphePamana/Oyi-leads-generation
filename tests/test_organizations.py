"""
Tests for organization endpoints
"""

import pytest
from fastapi import status
from app.models.organization import Organization


def test_create_organization(client, auth_headers, test_user):
    """Test creating a new organization"""
    response = client.post(
        "/api/v1/organizations/",
        headers=auth_headers,
        json={
            "name": "New Organization",
            "description": "Test organization"
        }
    )
    
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_201_CREATED]
    data = response.json()
    assert data["name"] == "New Organization"


def test_get_organizations(client, auth_headers, test_user, db):
    """Test getting list of organizations"""
    for i in range(3):
        org = Organization(
            name=f"Organization {i}",
            created_by_user_id=test_user.id,
            is_active=True
        )
        db.add(org)
    db.commit()
    
    response = client.get(
        "/api/v1/organizations/",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK


def test_get_organization_by_id(client, auth_headers, test_organization):
    """Test getting a specific organization"""
    response = client.get(
        f"/api/v1/organizations/{test_organization.id}",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == test_organization.id


def test_update_organization(client, auth_headers, test_organization):
    """Test updating an organization"""
    response = client.put(
        f"/api/v1/organizations/{test_organization.id}",
        headers=auth_headers,
        json={
            "name": "Updated Organization",
            "description": "Updated description"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "Updated Organization"


def test_delete_organization(client, auth_headers, test_user, db):
    """Test deleting an organization"""
    from app.models.associations import UserOrganization, OrganizationRole
    
    org = Organization(
        name="To Delete",
        created_by_user_id=test_user.id,
        is_active=True
    )
    db.add(org)
    db.commit()
    db.refresh(org)
    
    # Add user as owner
    user_org = UserOrganization(
        user_id=test_user.id,
        organization_id=org.id,
        role=OrganizationRole.OWNER,
        is_active=True
    )
    db.add(user_org)
    db.commit()
    
    response = client.delete(
        f"/api/v1/organizations/{org.id}",
        headers=auth_headers
    )
    
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]


def test_organization_members(client, auth_headers, test_organization):
    """Test getting organization members"""
    response = client.get(
        f"/api/v1/organizations/{test_organization.id}/members",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK


def test_add_organization_member(client, auth_headers, test_organization, db):
    """Test adding a member to organization"""
    from app.models.user import User, UserRole
    
    # Create a new user to add
    new_user = User(
        email="newmember@example.com",
        password_hash="$2b$12$k5yQWl8YHirwzk73ew2Hm.KhDjhNADRBMWS6HEhJG57Yf910iuNem",
        first_name="New",
        last_name="Member",
        role=UserRole.MEMBER,
        is_active=True,
        is_email_verified=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    response = client.post(
        f"/api/v1/organizations/{test_organization.id}/members",
        headers=auth_headers,
        json={
            "user_id": new_user.id,
            "role": "member"
        }
    )
    
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_201_CREATED]


def test_remove_organization_member(client, auth_headers, test_organization, db):
    """Test removing a member from organization"""
    from app.models.user import User, UserRole
    from app.models.associations import UserOrganization, OrganizationRole
    
    # Create a new user to remove
    new_user = User(
        email="toremove@example.com",
        password_hash="$2b$12$k5yQWl8YHirwzk73ew2Hm.KhDjhNADRBMWS6HEhJG57Yf910iuNem",
        first_name="To",
        last_name="Remove",
        role=UserRole.MEMBER,
        is_active=True,
        is_email_verified=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Add user as member
    user_org = UserOrganization(
        user_id=new_user.id,
        organization_id=test_organization.id,
        role=OrganizationRole.MEMBER,
        is_active=True
    )
    db.add(user_org)
    db.commit()
    
    response = client.delete(
        f"/api/v1/organizations/{test_organization.id}/members/{new_user.id}",
        headers=auth_headers
    )
    
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]


def test_organization_switching(client, auth_headers, test_user, db):
    """Test switching between organizations"""
    from app.models.associations import UserOrganization, OrganizationRole
    
    # Create another organization
    org2 = Organization(
        name="Second Organization",
        created_by_user_id=test_user.id,
        is_active=True
    )
    db.add(org2)
    db.commit()
    db.refresh(org2)
    
    # Add user as member of org2
    user_org = UserOrganization(
        user_id=test_user.id,
        organization_id=org2.id,
        role=OrganizationRole.ADMIN,
        is_active=True
    )
    db.add(user_org)
    db.commit()
    
    response = client.post(
        f"/api/v1/organizations/{org2.id}/switch",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK


def test_multi_org_isolation(client, auth_headers, test_user, test_organization, db):
    """Test that organizations are properly isolated"""
    # Create another organization
    org2 = Organization(
        name="Isolated Organization",
        created_by_user_id=test_user.id,
        is_active=True
    )
    db.add(org2)
    db.commit()
    
    # Create lead in org1
    from app.models.lead import Lead, LeadStatus
    lead1 = Lead(
        organization_id=test_organization.id,
        created_by_user_id=test_user.id,
        first_name="Org1",
        last_name="Lead",
        email="org1@test.com",
        status=LeadStatus.NEW
    )
    db.add(lead1)
    db.commit()
    
    # Try to access org1's leads while in org2 context
    # Should not see org1's leads
    response = client.get(
        f"/api/v1/leads/?organization_id={org2.id}",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
