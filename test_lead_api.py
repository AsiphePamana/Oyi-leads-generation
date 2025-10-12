#!/usr/bin/env python3
"""
Test script for Lead Management API endpoints
"""
import requests
import json
from datetime import datetime

# API Configuration
BASE_URL = "http://localhost:8000/api/v1"
TEST_EMAIL = "test@example.com"
TEST_PASSWORD = "testpassword123"

def get_auth_token():
    """Get authentication token"""
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    
    if response.status_code == 200:
        return response.json()["access_token"]
    else:
        print(f"❌ Failed to authenticate: {response.text}")
        return None

def test_lead_sources_api(token):
    """Test Lead Sources API endpoints"""
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n🔍 Testing Lead Sources API...")
    
    # Get lead sources
    response = requests.get(f"{BASE_URL}/lead-sources/", headers=headers)
    if response.status_code == 200:
        sources = response.json()
        print(f"✅ Retrieved {len(sources)} lead sources")
        
        if sources:
            # Test getting a specific source
            source_id = sources[0]["id"]
            response = requests.get(f"{BASE_URL}/lead-sources/{source_id}", headers=headers)
            if response.status_code == 200:
                print(f"✅ Retrieved lead source details: {response.json()['name']}")
            else:
                print(f"❌ Failed to get lead source details: {response.text}")
        
        # Get lead source stats
        response = requests.get(f"{BASE_URL}/lead-sources/stats", headers=headers)
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ Retrieved lead source statistics: {len(stats)} sources with stats")
        else:
            print(f"❌ Failed to get lead source stats: {response.text}")
            
    else:
        print(f"❌ Failed to get lead sources: {response.text}")

def test_leads_api(token):
    """Test Leads API endpoints"""
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n👥 Testing Leads API...")
    
    # Get organizations first
    response = requests.get(f"{BASE_URL}/organizations/", headers=headers)
    if response.status_code != 200:
        print(f"❌ Failed to get organizations: {response.text}")
        return
    
    organizations = response.json()
    if not organizations:
        print("❌ No organizations found")
        return
    
    org_id = organizations[0]["id"]
    
    # Get lead sources for the organization
    response = requests.get(f"{BASE_URL}/lead-sources/?organization_id={org_id}", headers=headers)
    source_id = None
    if response.status_code == 200:
        sources = response.json()
        if sources:
            source_id = sources[0]["id"]
    
    # Create a test lead
    lead_data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": f"john.doe.{datetime.now().timestamp()}@example.com",
        "phone": "+1234567890",
        "company": "Test Company Inc.",
        "job_title": "Software Engineer",
        "organization_id": org_id,
        "source_id": source_id,
        "estimated_value": 5000.00,
        "notes": "Test lead created via API"
    }
    
    response = requests.post(f"{BASE_URL}/leads/", json=lead_data, headers=headers)
    if response.status_code == 201:
        lead = response.json()
        lead_id = lead["id"]
        print(f"✅ Created test lead: {lead['first_name']} {lead['last_name']} (ID: {lead_id})")
        
        # Test getting the lead
        response = requests.get(f"{BASE_URL}/leads/{lead_id}", headers=headers)
        if response.status_code == 200:
            print(f"✅ Retrieved lead details")
        else:
            print(f"❌ Failed to get lead details: {response.text}")
        
        # Test updating the lead
        update_data = {
            "status": "contacted",
            "priority": "high",
            "lead_score": 85
        }
        
        response = requests.put(f"{BASE_URL}/leads/{lead_id}", json=update_data, headers=headers)
        if response.status_code == 200:
            updated_lead = response.json()
            print(f"✅ Updated lead status to: {updated_lead['status']}")
        else:
            print(f"❌ Failed to update lead: {response.text}")
        
        # Test lead notes
        note_data = {
            "lead_id": lead_id,
            "title": "Initial Contact",
            "content": "Had a great conversation about their software needs. Very interested in our solution.",
            "note_type": "call",
            "contact_method": "phone",
            "contact_duration": 30,
            "requires_follow_up": True
        }
        
        response = requests.post(f"{BASE_URL}/lead-notes/", json=note_data, headers=headers)
        if response.status_code == 201:
            note = response.json()
            print(f"✅ Created lead note: {note['title']}")
            
            # Get notes for the lead
            response = requests.get(f"{BASE_URL}/lead-notes/lead/{lead_id}", headers=headers)
            if response.status_code == 200:
                notes = response.json()
                print(f"✅ Retrieved {len(notes)} notes for lead")
            else:
                print(f"❌ Failed to get lead notes: {response.text}")
                
        else:
            print(f"❌ Failed to create lead note: {response.text}")
        
        # Test lead activities
        response = requests.get(f"{BASE_URL}/lead-notes/activities/lead/{lead_id}", headers=headers)
        if response.status_code == 200:
            activities = response.json()
            print(f"✅ Retrieved {len(activities)} activities for lead")
        else:
            print(f"❌ Failed to get lead activities: {response.text}")
            
    else:
        print(f"❌ Failed to create test lead: {response.text}")
        return
    
    # Test getting all leads
    response = requests.get(f"{BASE_URL}/leads/", headers=headers)
    if response.status_code == 200:
        leads_data = response.json()
        print(f"✅ Retrieved {leads_data['total']} total leads")
    else:
        print(f"❌ Failed to get leads list: {response.text}")
    
    # Test lead statistics
    response = requests.get(f"{BASE_URL}/leads/stats", headers=headers)
    if response.status_code == 200:
        stats = response.json()
        print(f"✅ Retrieved lead statistics: {stats['total_leads']} total leads")
    else:
        print(f"❌ Failed to get lead stats: {response.text}")
    
    # Test filtering leads
    response = requests.get(f"{BASE_URL}/leads/?status=contacted&priority=high", headers=headers)
    if response.status_code == 200:
        filtered_leads = response.json()
        print(f"✅ Filtered leads test: {filtered_leads['total']} leads match filters")
    else:
        print(f"❌ Failed to filter leads: {response.text}")

def test_activity_summary(token):
    """Test activity summary endpoint"""
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n📊 Testing Activity Summary...")
    
    response = requests.get(f"{BASE_URL}/lead-notes/activities/summary", headers=headers)
    if response.status_code == 200:
        summary = response.json()
        print(f"✅ Activity Summary:")
        print(f"   - Total activities: {summary['total_activities']}")
        print(f"   - Activities today: {summary['activities_today']}")
        print(f"   - Calls made: {summary['calls_made']}")
        print(f"   - Emails sent: {summary['emails_sent']}")
        print(f"   - Recent activities: {len(summary['recent_activities'])}")
    else:
        print(f"❌ Failed to get activity summary: {response.text}")

def main():
    """Main test function"""
    print("🚀 Testing Lead Management API Endpoints")
    print("=" * 50)
    
    # Get authentication token
    token = get_auth_token()
    if not token:
        print("❌ Cannot proceed without authentication")
        return
    
    print("✅ Authentication successful")
    
    # Test all endpoints
    test_lead_sources_api(token)
    test_leads_api(token)
    test_activity_summary(token)
    
    print("\n🎉 Lead API testing completed!")
    print("=" * 50)

if __name__ == "__main__":
    main()
