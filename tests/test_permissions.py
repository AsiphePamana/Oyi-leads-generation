"""
Tests for role-based access control (RBAC)
"""

import pytest
from fastapi import status


def test_member_cannot_access_admin_endpoints(client, auth_headers):
    """Test that members cannot access admin-only endpoints"""
    response = client.get(
        "/api/v1/admin/dashboard/stats",
        headers=auth_headers
    )
    
    # Should be forbidden (403) for members trying to access admin endpoints
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_admin_can_access_admin_endpoints(client, admin_headers, test_organization):
    """Test that admins can access admin endpoints"""
    response = client.get(
        "/api/v1/admin/dashboard/stats",
        headers=admin_headers
    )
    
    # Should succeed (200) for admin users
    assert response.status_code == status.HTTP_200_OK


def test_member_cannot_access_super_admin_endpoints(client, auth_headers):
    """Test that members cannot access super admin endpoints"""
    response = client.get(
        "/api/v1/super-admin/dashboard/stats",
        headers=auth_headers
    )
    
    # Should be forbidden (403) for members
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_admin_cannot_access_super_admin_endpoints(client, admin_headers):
    """Test that admins cannot access super admin endpoints"""
    response = client.get(
        "/api/v1/super-admin/dashboard/stats",
        headers=admin_headers
    )
    
    # Should be forbidden (403) for admins trying to access super admin endpoints
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_super_admin_can_access_all_endpoints(client, super_admin_headers, test_super_admin, test_organization, db):
    """Test that super admins can access all endpoints"""
    from app.models.associations import UserOrganization, OrganizationRole
    
    # Add super_admin to organization
    user_org = UserOrganization(
        user_id=test_super_admin.id,
        organization_id=test_organization.id,
        role=OrganizationRole.OWNER,
        is_active=True
    )
    db.add(user_org)
    db.commit()
    
    # Test admin endpoint
    response1 = client.get(
        "/api/v1/admin/dashboard/stats",
        headers=super_admin_headers
    )
    assert response1.status_code == status.HTTP_200_OK
    
    # Test super admin endpoint
    response2 = client.get(
        "/api/v1/super-admin/dashboard/stats",
        headers=super_admin_headers
    )
    assert response2.status_code == status.HTTP_200_OK
