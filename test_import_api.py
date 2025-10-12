#!/usr/bin/env python3
"""
Test script for Multi-Format Import API endpoints
"""
import requests
import json
import time
from io import StringIO
import csv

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

def create_test_csv():
    """Create a test CSV file in memory"""
    csv_data = StringIO()
    writer = csv.writer(csv_data)
    
    # Write header
    writer.writerow([
        'First Name', 'Last Name', 'Email', 'Phone', 'Company', 
        'Job Title', 'Website', 'Notes', 'Priority', 'Status'
    ])
    
    # Write test data
    test_leads = [
        ['John', 'Smith', 'john.smith@example.com', '+1-555-0101', 'Tech Corp', 
         'Software Engineer', 'https://techcorp.com', 'Interested in our product', 'high', 'new'],
        ['Jane', 'Doe', 'jane.doe@example.com', '+1-555-0102', 'Marketing Inc', 
         'Marketing Manager', 'https://marketinginc.com', 'Needs demo', 'medium', 'contacted'],
        ['Bob', 'Johnson', 'bob.johnson@example.com', '+1-555-0103', 'Sales LLC', 
         'Sales Director', 'https://salesllc.com', 'Hot lead', 'urgent', 'qualified'],
        ['Alice', 'Brown', 'alice.brown@example.com', '+1-555-0104', 'Design Studio', 
         'Creative Director', 'https://designstudio.com', 'Follow up next week', 'low', 'nurturing'],
        ['Charlie', 'Wilson', 'charlie.wilson@example.com', '+1-555-0105', 'Startup XYZ', 
         'CEO', 'https://startupxyz.com', 'Very interested', 'high', 'proposal']
    ]
    
    for lead in test_leads:
        writer.writerow(lead)
    
    csv_content = csv_data.getvalue()
    csv_data.close()
    
    return csv_content.encode('utf-8')

def test_import_api(token):
    """Test the import API endpoints"""
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n📊 Testing Multi-Format Import API...")
    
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
    print(f"✅ Using organization: {organizations[0]['name']} (ID: {org_id})")
    
    # Create test CSV data
    csv_content = create_test_csv()
    
    # Test 1: Parse CSV file
    print("\n📋 Step 1: Parsing CSV file...")
    
    files = {
        'file': ('test_leads.csv', csv_content, 'text/csv')
    }
    data = {
        'organization_id': org_id
    }
    
    response = requests.post(f"{BASE_URL}/import/parse", headers=headers, files=files, data=data)
    
    if response.status_code == 200:
        parse_result = response.json()
        session_id = parse_result['session_id']
        print(f"✅ File parsed successfully!")
        print(f"   - Session ID: {session_id}")
        print(f"   - File Type: {parse_result['file_info']['file_type']}")
        print(f"   - Total Records: {parse_result['total_records']}")
        print(f"   - Valid Records: {parse_result['valid_records_count']}")
        print(f"   - Invalid Records: {parse_result['invalid_records_count']}")
        
        if parse_result['invalid_records_count'] > 0:
            print("   - Invalid Records:")
            for record in parse_result['invalid_records'][:3]:  # Show first 3
                print(f"     Row {record['row']}: {', '.join(record['errors'])}")
        
        # Show field mapping
        print("   - Field Mapping:")
        for original, mapped in parse_result['field_mapping'].items():
            print(f"     '{original}' -> '{mapped}'")
        
    else:
        print(f"❌ Failed to parse file: {response.text}")
        return
    
    # Test 2: Confirm and start import
    print(f"\n🚀 Step 2: Starting import for session {session_id}...")
    
    import_data = {
        'default_status': 'new',
        'default_priority': 'medium',
        'skip_duplicates': True
    }
    
    response = requests.post(f"{BASE_URL}/import/confirm/{session_id}", headers=headers, data=import_data)
    
    if response.status_code == 200:
        confirm_result = response.json()
        print(f"✅ Import started successfully!")
        print(f"   - Status: {confirm_result['status']}")
        print(f"   - Message: {confirm_result['message']}")
    else:
        print(f"❌ Failed to start import: {response.text}")
        return
    
    # Test 3: Poll import status
    print(f"\n⏳ Step 3: Monitoring import progress...")
    
    max_polls = 10
    poll_count = 0
    
    while poll_count < max_polls:
        time.sleep(2)  # Wait 2 seconds between polls
        poll_count += 1
        
        response = requests.get(f"{BASE_URL}/import/status/{session_id}", headers=headers)
        
        if response.status_code == 200:
            status_result = response.json()
            print(f"   Poll {poll_count}: Status = {status_result['status']}")
            print(f"   Progress: {status_result['progress_percentage']:.1f}% "
                  f"({status_result['imported_count']}/{status_result['valid_records_count']} imported)")
            
            if status_result['failed_count'] > 0:
                print(f"   Failed: {status_result['failed_count']}")
            
            if status_result['status'] == 'completed':
                print(f"✅ Import completed successfully!")
                print(f"   - Total imported: {status_result['imported_count']}")
                print(f"   - Total failed: {status_result['failed_count']}")
                if status_result['errors']:
                    print(f"   - Errors: {status_result['errors'][:3]}")  # Show first 3 errors
                break
            elif status_result['status'] == 'failed':
                print(f"❌ Import failed!")
                print(f"   - Errors: {status_result['errors']}")
                break
        else:
            print(f"❌ Failed to get import status: {response.text}")
            break
    
    if poll_count >= max_polls:
        print("⚠️ Import monitoring timed out")
    
    # Test 4: Get import history
    print(f"\n📚 Step 4: Checking import history...")
    
    response = requests.get(f"{BASE_URL}/import/history", headers=headers)
    
    if response.status_code == 200:
        history = response.json()
        print(f"✅ Retrieved import history: {len(history)} sessions")
        
        for session in history[:3]:  # Show first 3 sessions
            print(f"   - {session['session_id'][:8]}... | "
                  f"{session['status']} | "
                  f"{session['imported_count']}/{session['total_records']} | "
                  f"{session['file_info']['filename']}")
    else:
        print(f"❌ Failed to get import history: {response.text}")
    
    # Test 5: Verify imported leads
    print(f"\n🔍 Step 5: Verifying imported leads...")
    
    response = requests.get(f"{BASE_URL}/leads/?limit=10", headers=headers)
    
    if response.status_code == 200:
        leads_data = response.json()
        print(f"✅ Current leads count: {leads_data['total']}")
        
        # Show some imported leads
        imported_leads = [lead for lead in leads_data['leads'] 
                         if any(email in lead['email'] for email in ['john.smith', 'jane.doe', 'bob.johnson'])]
        
        if imported_leads:
            print(f"   - Found {len(imported_leads)} imported leads:")
            for lead in imported_leads[:3]:
                print(f"     {lead['full_name']} ({lead['email']}) - {lead['status']}")
        else:
            print("   - No imported leads found in recent leads")
    else:
        print(f"❌ Failed to verify leads: {response.text}")
    
    # Cleanup: Delete import session
    print(f"\n🧹 Step 6: Cleaning up import session...")
    
    response = requests.delete(f"{BASE_URL}/import/session/{session_id}", headers=headers)
    
    if response.status_code == 200:
        print(f"✅ Import session deleted successfully")
    else:
        print(f"⚠️ Failed to delete import session: {response.text}")

def main():
    """Main test function"""
    print("🚀 Testing Multi-Format Import API")
    print("=" * 60)
    
    # Get authentication token
    token = get_auth_token()
    if not token:
        print("❌ Cannot proceed without authentication")
        return
    
    print("✅ Authentication successful")
    
    # Test import functionality
    test_import_api(token)
    
    print("\n🎉 Multi-Format Import API testing completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
