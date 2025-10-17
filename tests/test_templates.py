"""
Tests for email template endpoints
"""

import pytest
from fastapi import status
from app.models.email_template import EmailTemplate


def test_create_template(client, auth_headers, test_user, test_organization):
    """Test creating a new email template"""
    response = client.post(
        "/api/v1/email-templates/",
        headers=auth_headers,
        json={
            "name": "Test Template",
            "subject": "Hello {{first_name}}",
            "html_content": "<p>Hi {{first_name}},</p>",
            "text_content": "Hi {{first_name}},",
            "organization_id": test_organization.id
        }
    )
    
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_201_CREATED]
    data = response.json()
    assert data["name"] == "Test Template"


def test_get_templates(client, auth_headers, test_user, test_organization, db):
    """Test getting list of templates"""
    for i in range(3):
        template = EmailTemplate(
            name=f"Template {i}",
            subject="Test Subject",
            html_content="<p>Test</p>",
            text_content="Test",
            organization_id=test_organization.id,
            created_by_id=test_user.id
        )
        db.add(template)
    db.commit()
    
    response = client.get(
        f"/api/v1/email-templates/?organization_id={test_organization.id}",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK


def test_get_template_by_id(client, auth_headers, test_user, test_organization, db):
    """Test getting a specific template"""
    template = EmailTemplate(
        name="Test Template",
        subject="Test Subject",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    response = client.get(
        f"/api/v1/email-templates/{template.id}",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == template.id


def test_update_template(client, auth_headers, test_user, test_organization, db):
    """Test updating a template"""
    template = EmailTemplate(
        name="Old Name",
        subject="Old Subject",
        html_content="<p>Old</p>",
        text_content="Old",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    response = client.put(
        f"/api/v1/email-templates/{template.id}",
        headers=auth_headers,
        json={
            "name": "New Name",
            "subject": "New Subject"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK


def test_delete_template(client, auth_headers, test_user, test_organization, db):
    """Test deleting a template"""
    template = EmailTemplate(
        name="To Delete",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    response = client.delete(
        f"/api/v1/email-templates/{template.id}",
        headers=auth_headers
    )
    
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]


def test_duplicate_template(client, auth_headers, test_user, test_organization, db):
    """Test duplicating a template"""
    template = EmailTemplate(
        name="Original Template",
        subject="Test",
        html_content="<p>Test</p>",
        text_content="Test",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    response = client.post(
        f"/api/v1/email-templates/{template.id}/duplicate?new_name=Duplicated Template",
        headers=auth_headers
    )
    
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_201_CREATED]


def test_template_variables(client, auth_headers, test_user, test_organization, db):
    """Test template variable extraction"""
    template = EmailTemplate(
        name="Variable Template",
        subject="Hello {{first_name}}",
        html_content="<p>Hi {{first_name}} from {{company}}</p>",
        text_content="Hi {{first_name}} from {{company}}",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    response = client.get(
        f"/api/v1/email-templates/{template.id}/variables",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK


def test_template_preview(client, auth_headers, test_user, test_organization, db):
    """Test template preview with sample data"""
    template = EmailTemplate(
        name="Preview Template",
        subject="Hello {{first_name}}",
        html_content="<p>Hi {{first_name}}</p>",
        text_content="Hi {{first_name}}",
        organization_id=test_organization.id,
        created_by_id=test_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    response = client.post(
        f"/api/v1/email-templates/{template.id}/preview",
        headers=auth_headers,
        json={
            "first_name": "John",
            "company": "Acme Corp"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK
