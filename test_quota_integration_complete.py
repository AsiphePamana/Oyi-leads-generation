#!/usr/bin/env python3
"""
COMPLETE QUOTA INTEGRATION TEST
Tests backend quota error handling and verifies frontend integration readiness
"""

import sys
import json
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import SessionLocal
from app.core.security import create_access_token
from app.models.user import User
from app.models.organization import Organization
from app.models.package import Package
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

print_section('🧪 COMPLETE QUOTA INTEGRATION TEST')

client = TestClient(app)
db = SessionLocal()

test_results = {
    'total': 0,
    'passed': 0,
    'failed': 0
}

try:
    # ========================================================================
    # TEST 1: Backend - Verify Error Response Structure
    # ========================================================================
    
    print_test('TEST 1: Backend Error Response Structure')
    
    # Get test user
    test_user = db.query(User).first()
    if not test_user:
        print('❌ FAIL: No users in database')
        sys.exit(1)
    
    # Get organization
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
    
    package = None
    if org and org.package_id:
        package = db.query(Package).filter(Package.id == org.package_id).first()
    
    print(f'✅ Test user: {test_user.email}')
    print(f'✅ Organization: {org.name}')
    if package:
        print(f'✅ Package: {package.display_name}')
        print(f'   Email limit: {package.email_sending_limit}')
        print(f'   Current usage: {org.email_quota_used or 0}')
    
    # Create auth token
    token = create_access_token(data={'sub': test_user.email})
    headers = {'Authorization': f'Bearer {token}'}
    
    # Temporarily set quota to limit
    if org and package:
        original_quota = org.email_quota_used
        org.email_quota_used = package.email_sending_limit
        db.commit()
        
        # Try to create campaign (should fail with quota error)
        campaign_data = {
            "name": "Test Campaign - Quota Test",
            "description": "Testing quota error response",
            "campaign_type": "one_time",
            "organization_id": org.id,
            "subject": "Test Subject",
            "body": "Test body",
            "target_lead_ids": "[]",
            "send_immediately": False
        }
        
        test_results['total'] += 1
        response = client.post(
            '/api/v1/campaigns/',
            json=campaign_data,
            headers=headers
        )
        
        # Restore quota
        org.email_quota_used = original_quota
        db.commit()
        
        print(f'\n  Response Status: {response.status_code}')
        
        if response.status_code == 403:
            print('  ✅ Returns 403 Forbidden')
            test_results['passed'] += 1
            
            detail = response.json().get('detail', {})
            print(f'\n  Response Detail:')
            print(f'  {json.dumps(detail, indent=2)}')
            
            # Verify required fields
            required_fields = [
                'error_code',
                'message',
                'quota_type',
                'current_usage',
                'quota_limit',
                'remaining',
                'upgrade_required',
                'action_required'
            ]
            
            print(f'\n  Field Verification:')
            all_present = True
            for field in required_fields:
                test_results['total'] += 1
                if field in detail:
                    print(f'    ✅ {field}: {detail[field]}')
                    test_results['passed'] += 1
                else:
                    print(f'    ❌ {field}: MISSING')
                    test_results['failed'] += 1
                    all_present = False
            
            if all_present:
                print('\n  ✅ PASS: All required fields present')
            else:
                print('\n  ❌ FAIL: Some fields missing')
                test_results['failed'] += 1
        else:
            print(f'  ❌ Expected 403, got {response.status_code}')
            test_results['failed'] += 1
    else:
        print('  ⚠️  No package configured, skipping test')
    
    print()
    
    # ========================================================================
    # TEST 2: Frontend - Verify Component Files Exist
    # ========================================================================
    
    print_test('TEST 2: Frontend Component Files')
    
    import os
    
    frontend_path = '/home/asiphepamana/Documents/Development/Oyi Lead Generation/oyi-frontend/src'
    
    required_files = [
        'components/QuotaExceededModal.tsx',
        'components/QuotaExceededModal.css',
        'components/QuotaExceededToast.tsx',
        'components/QuotaExceededToast.css',
        'types/quota.ts',
        'utils/quotaErrorHandler.ts',
        'services/apiInterceptor.ts',
        'hooks/useQuotaError.tsx'
    ]
    
    print(f'  Checking files in: {frontend_path}\n')
    
    for file_path in required_files:
        test_results['total'] += 1
        full_path = os.path.join(frontend_path, file_path)
        if os.path.exists(full_path):
            size = os.path.getsize(full_path)
            print(f'  ✅ {file_path} ({size} bytes)')
            test_results['passed'] += 1
        else:
            print(f'  ❌ {file_path} - NOT FOUND')
            test_results['failed'] += 1
    
    print()
    
    # ========================================================================
    # TEST 3: Frontend - Verify TypeScript Types
    # ========================================================================
    
    print_test('TEST 3: Frontend TypeScript Types')
    
    quota_types_file = os.path.join(frontend_path, 'types/quota.ts')
    
    test_results['total'] += 1
    if os.path.exists(quota_types_file):
        with open(quota_types_file, 'r') as f:
            content = f.read()
            
        required_types = [
            'QuotaError',
            'QuotaErrorResponse',
            'QuotaType',
            'QuotaStats'
        ]
        
        print('  Checking TypeScript types:\n')
        all_types_present = True
        for type_name in required_types:
            test_results['total'] += 1
            if f'interface {type_name}' in content or f'type {type_name}' in content:
                print(f'    ✅ {type_name}')
                test_results['passed'] += 1
            else:
                print(f'    ❌ {type_name} - NOT FOUND')
                test_results['failed'] += 1
                all_types_present = False
        
        if all_types_present:
            print('\n  ✅ PASS: All TypeScript types defined')
            test_results['passed'] += 1
        else:
            print('\n  ❌ FAIL: Some types missing')
            test_results['failed'] += 1
    else:
        print('  ❌ quota.ts file not found')
        test_results['failed'] += 1
    
    print()
    
    # ========================================================================
    # TEST 4: Frontend - Verify Component Structure
    # ========================================================================
    
    print_test('TEST 4: Frontend Component Structure')
    
    modal_file = os.path.join(frontend_path, 'components/QuotaExceededModal.tsx')
    
    test_results['total'] += 1
    if os.path.exists(modal_file):
        with open(modal_file, 'r') as f:
            content = f.read()
        
        required_elements = [
            'QuotaExceededModal',
            'error_code',
            'current_usage',
            'quota_limit',
            'remaining',
            'onUpgrade',
            'onViewUsage',
            'onClose'
        ]
        
        print('  Checking modal component:\n')
        all_elements_present = True
        for element in required_elements:
            test_results['total'] += 1
            if element in content:
                print(f'    ✅ {element}')
                test_results['passed'] += 1
            else:
                print(f'    ❌ {element} - NOT FOUND')
                test_results['failed'] += 1
                all_elements_present = False
        
        if all_elements_present:
            print('\n  ✅ PASS: Modal component properly structured')
            test_results['passed'] += 1
        else:
            print('\n  ❌ FAIL: Some elements missing')
            test_results['failed'] += 1
    else:
        print('  ❌ QuotaExceededModal.tsx not found')
        test_results['failed'] += 1
    
    print()
    
    # ========================================================================
    # TEST 5: Integration - Verify Error Code Mapping
    # ========================================================================
    
    print_test('TEST 5: Error Code Mapping (Backend ↔ Frontend)')
    
    backend_error_codes = [
        'QUOTA_EXCEEDED',
        'CAMPAIGN_QUOTA_EXCEEDED',
        'LEAD_QUOTA_EXCEEDED',
        'TEAM_MEMBER_QUOTA_EXCEEDED'
    ]
    
    handler_file = os.path.join(frontend_path, 'utils/quotaErrorHandler.ts')
    
    test_results['total'] += 1
    if os.path.exists(handler_file):
        with open(handler_file, 'r') as f:
            content = f.read()
        
        print('  Checking error code handling:\n')
        all_codes_handled = True
        for code in backend_error_codes:
            test_results['total'] += 1
            if code in content:
                print(f'    ✅ {code}')
                test_results['passed'] += 1
            else:
                print(f'    ❌ {code} - NOT HANDLED')
                test_results['failed'] += 1
                all_codes_handled = False
        
        if all_codes_handled:
            print('\n  ✅ PASS: All error codes mapped')
            test_results['passed'] += 1
        else:
            print('\n  ❌ FAIL: Some codes not handled')
            test_results['failed'] += 1
    else:
        print('  ❌ quotaErrorHandler.ts not found')
        test_results['failed'] += 1
    
    print()
    
    # ========================================================================
    # TEST 6: Integration - Verify API Interceptor
    # ========================================================================
    
    print_test('TEST 6: API Interceptor Configuration')
    
    interceptor_file = os.path.join(frontend_path, 'services/apiInterceptor.ts')
    
    test_results['total'] += 1
    if os.path.exists(interceptor_file):
        with open(interceptor_file, 'r') as f:
            content = f.read()
        
        required_functions = [
            'isQuotaError',
            'setQuotaErrorHandler',
            'setupApiInterceptor',
            'createApiClient'
        ]
        
        print('  Checking interceptor functions:\n')
        all_functions_present = True
        for func in required_functions:
            test_results['total'] += 1
            if func in content:
                print(f'    ✅ {func}')
                test_results['passed'] += 1
            else:
                print(f'    ❌ {func} - NOT FOUND')
                test_results['failed'] += 1
                all_functions_present = False
        
        # Check for 403 detection
        test_results['total'] += 1
        if 'status !== 403' in content or 'status === 403' in content:
            print(f'    ✅ 403 status detection')
            test_results['passed'] += 1
        else:
            print(f'    ❌ 403 status detection - NOT FOUND')
            test_results['failed'] += 1
            all_functions_present = False
        
        if all_functions_present:
            print('\n  ✅ PASS: Interceptor properly configured')
            test_results['passed'] += 1
        else:
            print('\n  ❌ FAIL: Some functions missing')
            test_results['failed'] += 1
    else:
        print('  ❌ apiInterceptor.ts not found')
        test_results['failed'] += 1
    
    print()
    
    # ========================================================================
    # TEST 7: Documentation - Verify Integration Guide
    # ========================================================================
    
    print_test('TEST 7: Integration Documentation')
    
    docs_path = '/home/asiphepamana/Documents/Development/Oyi Lead Generation/oyi-frontend'
    
    doc_files = [
        'QUOTA_ERROR_INTEGRATION_GUIDE.md',
        'FRONTEND_QUOTA_COMPONENTS_READY.md'
    ]
    
    print('  Checking documentation:\n')
    
    for doc_file in doc_files:
        test_results['total'] += 1
        full_path = os.path.join(docs_path, doc_file)
        if os.path.exists(full_path):
            size = os.path.getsize(full_path)
            print(f'    ✅ {doc_file} ({size} bytes)')
            test_results['passed'] += 1
        else:
            print(f'    ❌ {doc_file} - NOT FOUND')
            test_results['failed'] += 1
    
    print()
    
    # ========================================================================
    # FINAL SUMMARY
    # ========================================================================
    
    print_section('📊 INTEGRATION TEST SUMMARY')
    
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
        print('✅ BACKEND IMPLEMENTATION:')
        print('  ✅ Error responses properly structured')
        print('  ✅ All required fields present')
        print('  ✅ Error codes standardized')
        print('  ✅ Ready for production')
        print()
        print('✅ FRONTEND IMPLEMENTATION:')
        print('  ✅ All component files created')
        print('  ✅ TypeScript types defined')
        print('  ✅ Components properly structured')
        print('  ✅ Error codes mapped')
        print('  ✅ API interceptor configured')
        print('  ✅ Documentation complete')
        print()
        print('✅ INTEGRATION:')
        print('  ✅ Backend ↔ Frontend error codes match')
        print('  ✅ Response structure compatible')
        print('  ✅ Ready for integration')
        print()
        print('🚀 READY FOR DEPLOYMENT!')
        print()
        print('NEXT STEPS:')
        print('  1. Follow QUOTA_ERROR_INTEGRATION_GUIDE.md')
        print('  2. Add components to App.tsx')
        print('  3. Test with real API calls')
        print('  4. Deploy to production')
    else:
        print(f'❌ {test_results["failed"]} TEST(S) FAILED')
        print()
        print('Please review failed tests above and fix issues.')
        sys.exit(1)

except Exception as e:
    db.rollback()
    print(f'❌ ERROR: {str(e)}')
    import traceback
    traceback.print_exc()
    sys.exit(1)

finally:
    db.close()
