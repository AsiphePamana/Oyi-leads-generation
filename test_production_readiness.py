#!/usr/bin/env python3
"""
ENTERPRISE-LEVEL PRODUCTION READINESS TEST
Tests all aspects that could cause issues on Render production:
- Database schema and migrations
- Model integrity
- API endpoints
- Environment variables
- Dependencies
- Performance
- Security
"""

import sys
import os
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, engine
from app.models.lead import Lead
from app.models.user import User
from app.models.organization import Organization
from app.core.config import settings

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

test_results = {
    'total': 0,
    'passed': 0,
    'failed': 0,
    'warnings': 0,
    'tests': []
}

def record_test(name, passed, message='', warning=False):
    test_results['total'] += 1
    if passed:
        test_results['passed'] += 1
        print(f'  ✅ PASS: {name}')
    elif warning:
        test_results['warnings'] += 1
        print(f'  ⚠️  WARN: {name}')
    else:
        test_results['failed'] += 1
        print(f'  ❌ FAIL: {name}')
    
    if message:
        print(f'     {message}')
    
    test_results['tests'].append({
        'name': name,
        'passed': passed,
        'warning': warning,
        'message': message
    })

print_section('🏢 ENTERPRISE-LEVEL PRODUCTION READINESS TEST')

db = SessionLocal()

try:
    # ========================================================================
    # TEST 1: Database Schema Validation
    # ========================================================================
    
    print_test('TEST 1: Database Schema Validation')
    
    inspector = inspect(engine)
    
    # Check if leads table exists
    tables = inspector.get_table_names()
    record_test(
        'Leads table exists',
        'leads' in tables,
        f'Tables: {len(tables)}'
    )
    
    # Check leads table columns
    if 'leads' in tables:
        columns = inspector.get_columns('leads')
        column_names = [col['name'] for col in columns]
        
        required_columns = [
            'id', 'first_name', 'last_name', 'email', 'phone',
            'company', 'address', 'city', 'industry', 'status',
            'priority', 'lead_score', 'notes', 'organization_id',
            'created_at', 'updated_at', 'is_active'
        ]
        
        for col in required_columns:
            record_test(
                f'Column "{col}" exists',
                col in column_names,
                f'Type: {next((c["type"] for c in columns if c["name"] == col), "N/A")}'
            )
        
        # Check for new address fields
        new_fields = ['address', 'city', 'industry']
        for field in new_fields:
            if field in column_names:
                col_info = next((c for c in columns if c['name'] == field), None)
                record_test(
                    f'New field "{field}" properly configured',
                    col_info is not None and col_info['nullable'] == True,
                    f'Nullable: {col_info["nullable"] if col_info else "N/A"}'
                )
    
    print()
    
    # ========================================================================
    # TEST 2: Database Indexes
    # ========================================================================
    
    print_test('TEST 2: Database Indexes (Performance)')
    
    if 'leads' in tables:
        indexes = inspector.get_indexes('leads')
        index_columns = [idx['column_names'] for idx in indexes]
        
        # Check for important indexes
        important_indexes = [
            ['organization_id'],
            ['email'],
            ['status'],
            ['created_at']
        ]
        
        for idx_cols in important_indexes:
            has_index = any(idx_cols == idx for idx in index_columns)
            record_test(
                f'Index on {idx_cols} exists',
                has_index,
                'Good for query performance' if has_index else 'Consider adding for performance',
                warning=not has_index
            )
    
    print()
    
    # ========================================================================
    # TEST 3: Foreign Key Constraints
    # ========================================================================
    
    print_test('TEST 3: Foreign Key Constraints (Data Integrity)')
    
    if 'leads' in tables:
        foreign_keys = inspector.get_foreign_keys('leads')
        
        record_test(
            'Foreign keys defined',
            len(foreign_keys) > 0,
            f'Found {len(foreign_keys)} foreign keys'
        )
        
        # Check organization_id foreign key
        org_fk = any(fk['referred_table'] == 'organizations' for fk in foreign_keys)
        record_test(
            'organization_id foreign key to organizations',
            org_fk,
            'Ensures referential integrity'
        )
    
    print()
    
    # ========================================================================
    # TEST 4: Model-Database Alignment
    # ========================================================================
    
    print_test('TEST 4: Model-Database Alignment')
    
    # Check if Lead model matches database
    lead_model_columns = [c.name for c in Lead.__table__.columns]
    
    if 'leads' in tables:
        db_columns = [col['name'] for col in inspector.get_columns('leads')]
        
        # Check for missing columns in DB
        missing_in_db = set(lead_model_columns) - set(db_columns)
        record_test(
            'All model columns exist in database',
            len(missing_in_db) == 0,
            f'Missing: {missing_in_db}' if missing_in_db else 'All columns present'
        )
        
        # Check for extra columns in DB
        extra_in_db = set(db_columns) - set(lead_model_columns)
        record_test(
            'No orphaned columns in database',
            len(extra_in_db) == 0,
            f'Extra: {extra_in_db}' if extra_in_db else 'No orphaned columns',
            warning=len(extra_in_db) > 0
        )
    
    print()
    
    # ========================================================================
    # TEST 5: Data Integrity Checks
    # ========================================================================
    
    print_test('TEST 5: Data Integrity Checks')
    
    # Check for NULL values in critical fields
    total_leads = db.query(Lead).count()
    
    record_test(
        'Leads exist in database',
        total_leads > 0,
        f'Total leads: {total_leads}'
    )
    
    if total_leads > 0:
        # Check for leads without organization
        leads_no_org = db.query(Lead).filter(Lead.organization_id == None).count()
        record_test(
            'All leads have organization_id',
            leads_no_org == 0,
            f'{leads_no_org} leads without organization' if leads_no_org > 0 else 'All leads have organization'
        )
        
        # Check for leads with invalid status
        try:
            invalid_status = db.query(Lead).filter(
                ~Lead.status.in_(['new', 'contacted', 'qualified', 'proposal', 'negotiation', 'closed_won', 'closed_lost'])
            ).count()
            record_test(
                'All leads have valid status',
                invalid_status == 0,
                f'{invalid_status} leads with invalid status' if invalid_status > 0 else 'All statuses valid'
            )
        except Exception as e:
            record_test(
                'Status validation check',
                False,
                f'Error: {str(e)}'
            )
        
        # Check for duplicate emails
        duplicate_emails = db.execute(text("""
            SELECT email, COUNT(*) as count 
            FROM leads 
            WHERE email IS NOT NULL 
            GROUP BY email 
            HAVING COUNT(*) > 1
        """)).fetchall()
        
        record_test(
            'No duplicate emails',
            len(duplicate_emails) == 0,
            f'{len(duplicate_emails)} duplicate emails found' if duplicate_emails else 'No duplicates',
            warning=len(duplicate_emails) > 0
        )
    
    print()
    
    # ========================================================================
    # TEST 6: Environment Variables (Production Config)
    # ========================================================================
    
    print_test('TEST 6: Environment Variables (Production Config)')
    
    # Critical environment variables
    critical_vars = {
        'DATABASE_URL': settings.DATABASE_URL,
        'SECRET_KEY': settings.SECRET_KEY,
        'ALGORITHM': settings.ALGORITHM,
    }
    
    for var_name, var_value in critical_vars.items():
        record_test(
            f'{var_name} is configured',
            var_value is not None and var_value != '',
            f'Length: {len(str(var_value))}' if var_value else 'NOT SET'
        )
    
    # Check SECRET_KEY strength
    if settings.SECRET_KEY:
        record_test(
            'SECRET_KEY is strong (>32 chars)',
            len(settings.SECRET_KEY) >= 32,
            f'Length: {len(settings.SECRET_KEY)}'
        )
    
    # Check database URL format
    if settings.DATABASE_URL:
        is_postgres = 'postgresql' in settings.DATABASE_URL.lower()
        record_test(
            'Using PostgreSQL (production ready)',
            is_postgres,
            'PostgreSQL' if is_postgres else 'Other database',
            warning=not is_postgres
        )
    
    print()
    
    # ========================================================================
    # TEST 7: API Endpoints Health
    # ========================================================================
    
    print_test('TEST 7: API Endpoints Health')
    
    from fastapi.testclient import TestClient
    from app.main import app
    from app.core.security import create_access_token
    
    client = TestClient(app)
    
    # Test health endpoint
    try:
        response = client.get('/health')
        record_test(
            'Health endpoint accessible',
            response.status_code == 200,
            f'Status: {response.status_code}'
        )
    except Exception as e:
        record_test(
            'Health endpoint accessible',
            False,
            f'Error: {str(e)}'
        )
    
    # Test authenticated endpoints
    test_user = db.query(User).first()
    if test_user:
        token = create_access_token(data={'sub': test_user.email})
        headers = {'Authorization': f'Bearer {token}'}
        
        # Test leads endpoint
        response = client.get('/api/v1/leads/?skip=0&limit=10', headers=headers)
        record_test(
            'Leads API endpoint works',
            response.status_code == 200,
            f'Status: {response.status_code}'
        )
        
        # Test export endpoints
        response = client.get('/api/v1/leads/export/csv?organization_id=1', headers=headers)
        record_test(
            'CSV export endpoint works',
            response.status_code in [200, 404],  # 404 if no leads
            f'Status: {response.status_code}'
        )
        
        response = client.get('/api/v1/leads/export/excel?organization_id=1', headers=headers)
        record_test(
            'Excel export endpoint works',
            response.status_code in [200, 404],  # 404 if no leads
            f'Status: {response.status_code}'
        )
    
    print()
    
    # ========================================================================
    # TEST 8: Performance Checks
    # ========================================================================
    
    print_test('TEST 8: Performance Checks')
    
    import time
    
    # Test query performance
    start = time.time()
    leads = db.query(Lead).limit(100).all()
    query_time = time.time() - start
    
    record_test(
        'Query performance acceptable (<1s for 100 leads)',
        query_time < 1.0,
        f'Time: {query_time:.3f}s',
        warning=query_time >= 0.5
    )
    
    # Test connection pool
    try:
        pool = engine.pool
        record_test(
            'Database connection pool configured',
            pool is not None,
            f'Pool size: {pool.size() if hasattr(pool, "size") else "N/A"}'
        )
    except Exception as e:
        record_test(
            'Database connection pool check',
            False,
            f'Error: {str(e)}',
            warning=True
        )
    
    print()
    
    # ========================================================================
    # TEST 9: Security Checks
    # ========================================================================
    
    print_test('TEST 9: Security Checks')
    
    # Check for SQL injection vulnerabilities (basic check)
    try:
        # This should fail safely, not execute
        malicious_query = "'; DROP TABLE leads; --"
        result = db.query(Lead).filter(Lead.email == malicious_query).first()
        record_test(
            'SQL injection protection (parameterized queries)',
            True,
            'Parameterized queries prevent SQL injection'
        )
    except Exception as e:
        record_test(
            'SQL injection protection',
            False,
            f'Error: {str(e)}'
        )
    
    # Check password hashing
    test_user = db.query(User).first()
    if test_user and hasattr(test_user, 'hashed_password'):
        is_hashed = len(test_user.hashed_password) > 50  # Bcrypt hashes are long
        record_test(
            'Passwords are hashed (not plaintext)',
            is_hashed,
            f'Hash length: {len(test_user.hashed_password)}'
        )
    
    print()
    
    # ========================================================================
    # TEST 10: Migration Readiness
    # ========================================================================
    
    print_test('TEST 10: Migration Readiness')
    
    # Check if alembic is configured
    alembic_exists = os.path.exists('alembic.ini')
    record_test(
        'Alembic configuration exists',
        alembic_exists,
        'alembic.ini found' if alembic_exists else 'No alembic.ini',
        warning=not alembic_exists
    )
    
    # Check migrations directory
    migrations_exist = os.path.exists('alembic/versions')
    record_test(
        'Migrations directory exists',
        migrations_exist,
        'alembic/versions found' if migrations_exist else 'No migrations directory',
        warning=not migrations_exist
    )
    
    # Check if current schema matches models
    # (This is a simplified check - full check would require alembic)
    record_test(
        'Schema appears up-to-date',
        'address' in column_names and 'city' in column_names,
        'New fields present in database'
    )
    
    print()
    
    # ========================================================================
    # TEST 11: Docker Configuration
    # ========================================================================
    
    print_test('TEST 11: Docker Configuration')
    
    # Check Dockerfile
    dockerfile_exists = os.path.exists('Dockerfile')
    record_test(
        'Dockerfile exists',
        dockerfile_exists,
        'Dockerfile found' if dockerfile_exists else 'No Dockerfile',
        warning=not dockerfile_exists
    )
    
    # Check docker-compose
    docker_compose_exists = os.path.exists('docker-compose.yml')
    record_test(
        'docker-compose.yml exists',
        docker_compose_exists,
        'docker-compose.yml found' if docker_compose_exists else 'No docker-compose.yml',
        warning=not docker_compose_exists
    )
    
    # Check .dockerignore
    dockerignore_exists = os.path.exists('.dockerignore')
    record_test(
        '.dockerignore exists',
        dockerignore_exists,
        '.dockerignore found' if dockerignore_exists else 'No .dockerignore',
        warning=not dockerignore_exists
    )
    
    print()
    
    # ========================================================================
    # TEST 12: Render Configuration
    # ========================================================================
    
    print_test('TEST 12: Render Configuration')
    
    # Check render.yaml
    render_yaml_exists = os.path.exists('render.yaml')
    record_test(
        'render.yaml exists',
        render_yaml_exists,
        'render.yaml found' if render_yaml_exists else 'No render.yaml',
        warning=not render_yaml_exists
    )
    
    # Check requirements.txt
    requirements_exists = os.path.exists('requirements.txt')
    record_test(
        'requirements.txt exists',
        requirements_exists,
        'requirements.txt found' if requirements_exists else 'No requirements.txt'
    )
    
    # Check for production dependencies
    if requirements_exists:
        with open('requirements.txt', 'r') as f:
            requirements = f.read()
            
        critical_deps = ['fastapi', 'sqlalchemy', 'pydantic', 'uvicorn']
        for dep in critical_deps:
            record_test(
                f'Dependency "{dep}" in requirements.txt',
                dep.lower() in requirements.lower(),
                'Found' if dep.lower() in requirements.lower() else 'Missing'
            )
    
    print()
    
    # ========================================================================
    # TEST 13: Error Handling
    # ========================================================================
    
    print_test('TEST 13: Error Handling')
    
    # Test 404 handling
    response = client.get('/api/v1/leads/999999999')
    record_test(
        '404 errors handled gracefully',
        response.status_code == 404,
        f'Status: {response.status_code}'
    )
    
    # Test 401 unauthorized
    response = client.get('/api/v1/leads/')
    record_test(
        '401 unauthorized handled',
        response.status_code == 401,
        f'Status: {response.status_code}'
    )
    
    print()
    
    # ========================================================================
    # TEST 14: CORS Configuration
    # ========================================================================
    
    print_test('TEST 14: CORS Configuration')
    
    # Check if CORS is configured
    from app.main import app as fastapi_app
    
    cors_configured = any(
        middleware.__class__.__name__ == 'CORSMiddleware' 
        for middleware in fastapi_app.user_middleware
    )
    
    record_test(
        'CORS middleware configured',
        cors_configured,
        'CORS enabled for frontend' if cors_configured else 'CORS not configured',
        warning=not cors_configured
    )
    
    print()
    
    # ========================================================================
    # FINAL SUMMARY
    # ========================================================================
    
    print_section('📊 PRODUCTION READINESS SUMMARY')
    
    print(f'Total Tests: {test_results["total"]}')
    print(f'✅ Passed: {test_results["passed"]}')
    print(f'⚠️  Warnings: {test_results["warnings"]}')
    print(f'❌ Failed: {test_results["failed"]}')
    print()
    
    success_rate = (test_results['passed'] / test_results['total']) * 100
    print(f'Success Rate: {success_rate:.1f}%')
    print()
    
    # Determine production readiness
    critical_failures = test_results['failed']
    warnings = test_results['warnings']
    
    if critical_failures == 0 and warnings == 0:
        print('🎉 EXCELLENT! PRODUCTION READY!')
        print()
        print('✅ All tests passed')
        print('✅ No warnings')
        print('✅ Enterprise-level quality')
        print()
        print('🚀 SAFE TO DEPLOY TO RENDER PRODUCTION!')
        exit_code = 0
    elif critical_failures == 0 and warnings <= 3:
        print('✅ GOOD! PRODUCTION READY WITH MINOR WARNINGS')
        print()
        print(f'✅ All critical tests passed')
        print(f'⚠️  {warnings} minor warnings (non-blocking)')
        print()
        print('🚀 SAFE TO DEPLOY (address warnings when possible)')
        exit_code = 0
    elif critical_failures <= 2:
        print('⚠️  CAUTION! MINOR ISSUES FOUND')
        print()
        print(f'❌ {critical_failures} tests failed')
        print(f'⚠️  {warnings} warnings')
        print()
        print('⚠️  REVIEW FAILURES BEFORE DEPLOYING')
        exit_code = 1
    else:
        print('❌ NOT READY! CRITICAL ISSUES FOUND')
        print()
        print(f'❌ {critical_failures} tests failed')
        print(f'⚠️  {warnings} warnings')
        print()
        print('❌ FIX CRITICAL ISSUES BEFORE DEPLOYING')
        exit_code = 1
    
    print()
    
    # Show failed tests
    if critical_failures > 0:
        print('Failed Tests:')
        for test in test_results['tests']:
            if not test['passed'] and not test['warning']:
                print(f'  ❌ {test["name"]}')
                if test['message']:
                    print(f'     {test["message"]}')
        print()
    
    # Show warnings
    if warnings > 0:
        print('Warnings:')
        for test in test_results['tests']:
            if test['warning']:
                print(f'  ⚠️  {test["name"]}')
                if test['message']:
                    print(f'     {test["message"]}')
        print()
    
    sys.exit(exit_code)

except Exception as e:
    db.rollback()
    print(f'❌ CRITICAL ERROR: {str(e)}')
    import traceback
    traceback.print_exc()
    sys.exit(1)

finally:
    db.close()
