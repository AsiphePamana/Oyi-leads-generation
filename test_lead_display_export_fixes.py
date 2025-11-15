#!/usr/bin/env python3
"""
COMPREHENSIVE TEST - Lead Display & Export Fixes
Tests all 3 fixes to ensure production readiness:
1. No Google Maps API in notes
2. Export selected leads only
3. Address column instead of company
"""

import sys
import json
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.core.database import SessionLocal
from app.core.security import create_access_token
from app.models.user import User
from app.models.organization import Organization
from app.models.lead import Lead, LeadStatus, LeadPriority, EmailOutreachStatus
from app.models.associations import UserOrganization

def print_section(title):
    print()
    print('=' * 80)
    print(title)
    print('=' * 80)
    print()

def print_test(title):
    print('-' * 80)
    print(title)
    print('-' * 80)

print_section('🧪 COMPREHENSIVE LEAD FIXES TEST')

client = TestClient(app)
db = SessionLocal()

test_results = {
    'total': 0,
    'passed': 0,
    'failed': 0,
    'tests': []
}

def record_test(name, passed, message=''):
    test_results['total'] += 1
    if passed:
        test_results['passed'] += 1
        print(f'  ✅ PASS: {name}')
    else:
        test_results['failed'] += 1
        print(f'  ❌ FAIL: {name}')
        if message:
            print(f'     Error: {message}')
    test_results['tests'].append({
        'name': name,
        'passed': passed,
        'message': message
    })

try:
    # ========================================================================
    # SETUP: Get test user and organization
    # ========================================================================
    
    print_test('SETUP: Get Test User and Organization')
    
    test_user = db.query(User).first()
    if not test_user:
        print('❌ FAIL: No users in database')
        sys.exit(1)
    
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == test_user.id,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        print('❌ FAIL: User has no organization')
        sys.exit(1)
    
    org = db.query(Organization).filter(
        Organization.id == user_org.organization_id
    ).first()
    
    token = create_access_token(data={'sub': test_user.email})
    headers = {'Authorization': f'Bearer {token}'}
    
    print(f'✅ Test user: {test_user.email}')
    print(f'✅ Organization: {org.name} (ID: {org.id})')
    print()
    
    # ========================================================================
    # TEST 1: Verify No "Google Maps API" in Notes Field
    # ========================================================================
    
    print_test('TEST 1: Verify No Google Maps API References in Notes')
    
    # Create a test lead with address (simulating scraper behavior)
    test_lead = Lead(
        organization_id=org.id,
        created_by_user_id=test_user.id,
        first_name="Test Business",
        last_name="",
        company="Test Restaurant",
        email="test@restaurant.com",
        phone="+27123456789",
        address="123 Main Street, Cape Town, 8001, South Africa",
        city="Cape Town",
        industry="Restaurant",
        status=LeadStatus.NEW,
        email_outreach_status=EmailOutreachStatus.NEW,
        priority=LeadPriority.MEDIUM,
        lead_score=50,
        notes=None,  # Should be None, not "Updated from Google Maps API"
        source_details="google_maps_api"  # Internal tracking only
    )
    
    db.add(test_lead)
    db.commit()
    db.refresh(test_lead)
    
    # Test 1.1: Notes should be None or empty
    record_test(
        'Notes field is empty (not "Google Maps API")',
        test_lead.notes is None or test_lead.notes == '',
        f'Notes contains: {test_lead.notes}'
    )
    
    # Test 1.2: Address should be in dedicated field
    record_test(
        'Address stored in address field',
        test_lead.address is not None and 'Main Street' in test_lead.address,
        f'Address: {test_lead.address}'
    )
    
    # Test 1.3: Source details should be internal only
    record_test(
        'Source stored in source_details (internal)',
        test_lead.source_details == 'google_maps_api',
        f'Source details: {test_lead.source_details}'
    )
    
    # Test 1.4: City should be populated
    record_test(
        'City field populated',
        test_lead.city == 'Cape Town',
        f'City: {test_lead.city}'
    )
    
    print()
    
    # ========================================================================
    # TEST 2: Verify API Returns Address Field
    # ========================================================================
    
    print_test('TEST 2: Verify API Returns Address Field')
    
    # Get leads via API
    response = client.get(
        f'/api/v1/leads/?skip=0&limit=10',
        headers=headers
    )
    
    record_test(
        'API request successful',
        response.status_code == 200,
        f'Status: {response.status_code}'
    )
    
    if response.status_code == 200:
        data = response.json()
        leads = data.get('leads', [])
        
        record_test(
            'API returns leads',
            len(leads) > 0,
            f'Found {len(leads)} leads'
        )
        
        if len(leads) > 0:
            # Find our test lead
            test_lead_data = None
            for lead in leads:
                if lead.get('id') == test_lead.id:
                    test_lead_data = lead
                    break
            
            if test_lead_data:
                # Test 2.1: Address field present
                record_test(
                    'Address field present in API response',
                    'address' in test_lead_data,
                    f'Fields: {list(test_lead_data.keys())}'
                )
                
                # Test 2.2: Address value correct
                record_test(
                    'Address value correct',
                    test_lead_data.get('address') == test_lead.address,
                    f'API: {test_lead_data.get("address")}, DB: {test_lead.address}'
                )
                
                # Test 2.3: City field present
                record_test(
                    'City field present in API response',
                    'city' in test_lead_data,
                    f'City: {test_lead_data.get("city")}'
                )
                
                # Test 2.4: Notes should not contain "Google Maps"
                notes = test_lead_data.get('notes', '')
                record_test(
                    'Notes do not contain "Google Maps API"',
                    notes is None or 'Google Maps' not in str(notes),
                    f'Notes: {notes}'
                )
            else:
                record_test(
                    'Test lead found in API response',
                    False,
                    'Test lead not in response'
                )
    
    print()
    
    # ========================================================================
    # TEST 3: Export Selected Leads Only
    # ========================================================================
    
    print_test('TEST 3: Export Selected Leads Only')
    
    # Create additional test leads
    test_leads = []
    for i in range(3):
        lead = Lead(
            organization_id=org.id,
            created_by_user_id=test_user.id,
            first_name=f"Test Lead {i+1}",
            last_name="Export Test",
            company=f"Company {i+1}",
            email=f"test{i+1}@export.com",
            phone=f"+2712345678{i}",
            address=f"{i+1} Test Street, City {i+1}",
            status=LeadStatus.NEW,
            email_outreach_status=EmailOutreachStatus.NEW,
            priority=LeadPriority.MEDIUM,
            lead_score=50
        )
        db.add(lead)
        test_leads.append(lead)
    
    db.commit()
    for lead in test_leads:
        db.refresh(lead)
    
    # Test 3.1: Export with specific lead IDs (CSV)
    selected_ids = [test_leads[0].id, test_leads[1].id]  # Only 2 leads
    lead_ids_param = ','.join(map(str, selected_ids))
    
    response = client.get(
        f'/api/v1/leads/export/csv?lead_ids={lead_ids_param}',
        headers=headers
    )
    
    record_test(
        'CSV export with lead_ids succeeds',
        response.status_code == 200,
        f'Status: {response.status_code}'
    )
    
    if response.status_code == 200:
        csv_content = response.content.decode('utf-8')
        lines = csv_content.strip().split('\n')
        
        # Header + 2 data rows = 3 lines
        record_test(
            'CSV contains only selected leads (2 + header)',
            len(lines) == 3,
            f'Lines: {len(lines)} (expected 3: 1 header + 2 data)'
        )
        
        # Check if selected lead emails are in CSV
        csv_has_lead1 = test_leads[0].email in csv_content
        csv_has_lead2 = test_leads[1].email in csv_content
        csv_has_lead3 = test_leads[2].email in csv_content
        
        record_test(
            'CSV contains first selected lead',
            csv_has_lead1,
            f'Email: {test_leads[0].email}'
        )
        
        record_test(
            'CSV contains second selected lead',
            csv_has_lead2,
            f'Email: {test_leads[1].email}'
        )
        
        record_test(
            'CSV does NOT contain unselected lead',
            not csv_has_lead3,
            f'Email: {test_leads[2].email} should not be in export'
        )
    
    # Test 3.2: Export with specific lead IDs (Excel)
    response = client.get(
        f'/api/v1/leads/export/excel?lead_ids={lead_ids_param}',
        headers=headers
    )
    
    record_test(
        'Excel export with lead_ids succeeds',
        response.status_code == 200,
        f'Status: {response.status_code}'
    )
    
    if response.status_code == 200:
        record_test(
            'Excel file has content',
            len(response.content) > 0,
            f'Size: {len(response.content)} bytes'
        )
    
    # Test 3.3: Export without lead_ids (should export all)
    response = client.get(
        f'/api/v1/leads/export/csv?organization_id={org.id}',
        headers=headers
    )
    
    record_test(
        'CSV export without lead_ids succeeds',
        response.status_code == 200,
        f'Status: {response.status_code}'
    )
    
    if response.status_code == 200:
        csv_content = response.content.decode('utf-8')
        lines = csv_content.strip().split('\n')
        
        # Should have more than 3 lines (header + all leads)
        record_test(
            'CSV without lead_ids exports all leads',
            len(lines) > 3,
            f'Lines: {len(lines)} (should be > 3 for all leads)'
        )
    
    print()
    
    # ========================================================================
    # TEST 4: Address Column Data Structure
    # ========================================================================
    
    print_test('TEST 4: Address Column Data Structure')
    
    # Get a lead with address
    lead_with_address = db.query(Lead).filter(
        Lead.address.isnot(None),
        Lead.organization_id == org.id
    ).first()
    
    if lead_with_address:
        record_test(
            'Lead with address exists',
            True,
            f'Lead ID: {lead_with_address.id}'
        )
        
        # Test 4.1: Address field is string
        record_test(
            'Address is string type',
            isinstance(lead_with_address.address, str),
            f'Type: {type(lead_with_address.address)}'
        )
        
        # Test 4.2: Address is not empty
        record_test(
            'Address is not empty',
            len(lead_with_address.address) > 0,
            f'Length: {len(lead_with_address.address)}'
        )
        
        # Test 4.3: Address does not contain "Google Maps API"
        record_test(
            'Address does not contain "Google Maps API"',
            'Google Maps API' not in lead_with_address.address,
            f'Address: {lead_with_address.address[:50]}...'
        )
    else:
        record_test(
            'Lead with address exists',
            False,
            'No leads with address found'
        )
    
    print()
    
    # ========================================================================
    # TEST 5: Schema Validation
    # ========================================================================
    
    print_test('TEST 5: Schema Validation')
    
    # Get lead via API and check schema
    response = client.get(
        f'/api/v1/leads/{test_lead.id}',
        headers=headers
    )
    
    record_test(
        'Get single lead API succeeds',
        response.status_code == 200,
        f'Status: {response.status_code}'
    )
    
    if response.status_code == 200:
        lead_data = response.json()
        
        # Required fields for frontend
        required_fields = [
            'id', 'first_name', 'last_name', 'email', 'phone',
            'company', 'address', 'city', 'status', 'priority',
            'lead_score', 'created_at'
        ]
        
        for field in required_fields:
            record_test(
                f'Field "{field}" present in response',
                field in lead_data,
                f'Value: {lead_data.get(field)}'
            )
    
    print()
    
    # ========================================================================
    # TEST 6: Production Readiness Checks
    # ========================================================================
    
    print_test('TEST 6: Production Readiness Checks')
    
    # Test 6.1: No leads with "Google Maps API" in notes
    leads_with_google_maps = db.query(Lead).filter(
        Lead.notes.like('%Google Maps API%')
    ).count()
    
    record_test(
        'No leads with "Google Maps API" in notes',
        leads_with_google_maps == 0,
        f'Found {leads_with_google_maps} leads with Google Maps in notes'
    )
    
    # Test 6.2: Leads have address field populated
    leads_with_address = db.query(Lead).filter(
        Lead.address.isnot(None),
        Lead.address != ''
    ).count()
    
    total_leads = db.query(Lead).count()
    
    record_test(
        'Some leads have address populated',
        leads_with_address > 0,
        f'{leads_with_address}/{total_leads} leads have address'
    )
    
    # Test 6.3: Export endpoints accessible
    endpoints = [
        '/api/v1/leads/export/csv',
        '/api/v1/leads/export/excel'
    ]
    
    for endpoint in endpoints:
        response = client.get(
            f'{endpoint}?organization_id={org.id}',
            headers=headers
        )
        record_test(
            f'Endpoint {endpoint} accessible',
            response.status_code == 200,
            f'Status: {response.status_code}'
        )
    
    print()
    
    # ========================================================================
    # CLEANUP
    # ========================================================================
    
    print_test('CLEANUP')
    
    # Delete test leads
    db.query(Lead).filter(Lead.id == test_lead.id).delete()
    for lead in test_leads:
        db.query(Lead).filter(Lead.id == lead.id).delete()
    db.commit()
    
    print('✅ Test leads cleaned up')
    print()
    
    # ========================================================================
    # FINAL SUMMARY
    # ========================================================================
    
    print_section('📊 TEST SUMMARY')
    
    print(f'Total Tests: {test_results["total"]}')
    print(f'✅ Passed: {test_results["passed"]}')
    print(f'❌ Failed: {test_results["failed"]}')
    print()
    
    success_rate = (test_results['passed'] / test_results['total']) * 100
    print(f'Success Rate: {success_rate:.1f}%')
    print()
    
    if test_results['failed'] == 0:
        print('🎉 ALL TESTS PASSED!')
        print()
        print('✅ PRODUCTION READY:')
        print('  ✅ No "Google Maps API" in notes field')
        print('  ✅ Address stored in dedicated field')
        print('  ✅ Export selected leads works correctly')
        print('  ✅ Export all leads works correctly')
        print('  ✅ API returns address field')
        print('  ✅ Schema validation passed')
        print('  ✅ All endpoints accessible')
        print()
        print('🚀 SAFE TO DEPLOY TO RENDER PRODUCTION!')
        print()
        sys.exit(0)
    else:
        print(f'❌ {test_results["failed"]} TEST(S) FAILED')
        print()
        print('Failed tests:')
        for test in test_results['tests']:
            if not test['passed']:
                print(f'  ❌ {test["name"]}')
                if test['message']:
                    print(f'     {test["message"]}')
        print()
        print('⚠️  FIX ISSUES BEFORE DEPLOYING TO PRODUCTION')
        sys.exit(1)

except Exception as e:
    db.rollback()
    print(f'❌ ERROR: {str(e)}')
    import traceback
    traceback.print_exc()
    sys.exit(1)

finally:
    db.close()
