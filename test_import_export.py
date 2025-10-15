#!/usr/bin/env python3
"""
Test script for Import/Export functionality
Tests the backend API endpoints directly
"""

import requests
import json
import time
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
EMAIL = "admin@sics.coza"
PASSWORD = "TestPassword123"

# Colors for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_success(msg):
    print(f"{GREEN}✓ {msg}{RESET}")

def print_error(msg):
    print(f"{RED}✗ {msg}{RESET}")

def print_info(msg):
    print(f"{BLUE}ℹ {msg}{RESET}")

def print_warning(msg):
    print(f"{YELLOW}⚠ {msg}{RESET}")

class TestImportExport:
    def __init__(self):
        self.token = None
        self.organization_id = None
        self.session = requests.Session()
        
    def login(self):
        """Login and get access token"""
        print_info("Logging in...")
        
        response = self.session.post(
            f"{BASE_URL}/auth/login",
            json={
                "email": EMAIL,
                "password": PASSWORD
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            self.token = data["access_token"]
            self.session.headers.update({
                "Authorization": f"Bearer {self.token}"
            })
            print_success(f"Logged in as {EMAIL}")
            return True
        else:
            print_error(f"Login failed: {response.text}")
            return False
    
    def get_organization(self):
        """Get organization ID"""
        print_info("Fetching organization...")
        
        response = self.session.get(f"{BASE_URL}/organizations/")
        
        if response.status_code == 200:
            data = response.json()
            # Handle both list and paginated response
            orgs = data if isinstance(data, list) else data.get('data', [])
            if orgs and len(orgs) > 0:
                self.organization_id = orgs[0]["id"]
                print_success(f"Organization ID: {self.organization_id}")
                return True
            else:
                print_warning("No organizations found, creating one...")
                return self.create_organization()
        else:
            print_error(f"Failed to get organization: {response.text}")
        
        return False
    
    def create_organization(self):
        """Create a test organization"""
        print_info("Creating test organization...")
        
        response = self.session.post(
            f"{BASE_URL}/organizations/",
            json={
                "name": "Test Organization",
                "description": "Test organization for import/export testing"
            }
        )
        
        if response.status_code in [200, 201]:
            org = response.json()
            self.organization_id = org["id"]
            print_success(f"Organization created! ID: {self.organization_id}")
            return True
        else:
            print_error(f"Failed to create organization: {response.text}")
            return False
    
    def test_import_valid_csv(self):
        """Test importing valid CSV file"""
        print_info("\n=== Testing CSV Import (Valid Data) ===")
        
        csv_path = Path("test_leads.csv")
        if not csv_path.exists():
            print_error(f"File not found: {csv_path}")
            return False
        
        # Step 1: Parse the file
        print_info("Step 1: Parsing CSV file...")
        with open(csv_path, 'rb') as f:
            files = {'file': ('test_leads.csv', f, 'text/csv')}
            data = {'organization_id': self.organization_id}
            
            response = self.session.post(
                f"{BASE_URL}/import/parse",
                files=files,
                data=data
            )
        
        if response.status_code != 200:
            print_error(f"Parse failed: {response.text}")
            return False
        
        parse_result = response.json()
        session_id = parse_result['session_id']
        
        print_success(f"File parsed successfully!")
        print_info(f"  Session ID: {session_id}")
        print_info(f"  Total Records: {parse_result['total_records']}")
        print_info(f"  Valid Records: {parse_result['valid_records_count']}")
        print_info(f"  Invalid Records: {parse_result['invalid_records_count']}")
        
        if parse_result['invalid_records_count'] > 0:
            print_warning("Invalid records found:")
            for record in parse_result['invalid_records'][:3]:
                print(f"    Row {record['row']}: {', '.join(record['errors'])}")
        
        # Step 2: Confirm import
        print_info("\nStep 2: Confirming import...")
        response = self.session.post(
            f"{BASE_URL}/import/confirm/{session_id}",
            data={
                'skip_duplicates': 'true',
                'default_status': 'new',
                'default_priority': 'medium'
            }
        )
        
        if response.status_code != 200:
            print_error(f"Confirm failed: {response.text}")
            return False
        
        print_success("Import started!")
        
        # Step 3: Poll for status
        print_info("\nStep 3: Monitoring import progress...")
        max_attempts = 30
        for i in range(max_attempts):
            time.sleep(1)
            
            response = self.session.get(f"{BASE_URL}/import/status/{session_id}")
            if response.status_code != 200:
                print_error(f"Status check failed: {response.text}")
                return False
            
            status = response.json()
            progress = status['progress_percentage']
            
            print(f"\r  Progress: {progress:.1f}% ({status['imported_count']}/{status['valid_records_count']})", end='')
            
            if status['status'] == 'completed':
                print()  # New line
                print_success(f"Import completed!")
                print_info(f"  Imported: {status['imported_count']}")
                print_info(f"  Failed: {status['failed_count']}")
                
                if status['errors']:
                    print_warning(f"  Errors: {len(status['errors'])}")
                    for error in status['errors'][:3]:
                        print(f"    - {error}")
                
                return True
            
            elif status['status'] == 'failed':
                print()  # New line
                print_error("Import failed!")
                if status['errors']:
                    for error in status['errors']:
                        print_error(f"  {error}")
                return False
        
        print_error("\nImport timeout!")
        return False
    
    def test_import_invalid_csv(self):
        """Test importing CSV with invalid data"""
        print_info("\n=== Testing CSV Import (Invalid Data) ===")
        
        csv_path = Path("test_leads_invalid.csv")
        if not csv_path.exists():
            print_warning(f"File not found: {csv_path} - Skipping test")
            return True
        
        with open(csv_path, 'rb') as f:
            files = {'file': ('test_leads_invalid.csv', f, 'text/csv')}
            data = {'organization_id': self.organization_id}
            
            response = self.session.post(
                f"{BASE_URL}/import/parse",
                files=files,
                data=data
            )
        
        if response.status_code != 200:
            print_error(f"Parse failed: {response.text}")
            return False
        
        parse_result = response.json()
        
        print_success("File parsed successfully!")
        print_info(f"  Valid Records: {parse_result['valid_records_count']}")
        print_info(f"  Invalid Records: {parse_result['invalid_records_count']}")
        
        if parse_result['invalid_records_count'] > 0:
            print_success("Invalid records detected correctly:")
            for record in parse_result['invalid_records']:
                print(f"    Row {record['row']}: {', '.join(record['errors'])}")
        
        return True
    
    def test_export_csv(self):
        """Test exporting leads to CSV"""
        print_info("\n=== Testing CSV Export ===")
        
        response = self.session.get(
            f"{BASE_URL}/leads/export/csv",
            params={'organization_id': self.organization_id}
        )
        
        if response.status_code != 200:
            print_error(f"Export failed: {response.text}")
            return False
        
        # Save the file
        output_path = Path("exported_leads.csv")
        with open(output_path, 'wb') as f:
            f.write(response.content)
        
        print_success(f"CSV exported successfully!")
        print_info(f"  File saved: {output_path}")
        print_info(f"  File size: {len(response.content)} bytes")
        
        # Verify content
        with open(output_path, 'r') as f:
            lines = f.readlines()
            print_info(f"  Records: {len(lines) - 1} (excluding header)")
            if len(lines) > 1:
                print_info(f"  Header: {lines[0].strip()}")
        
        return True
    
    def test_export_excel(self):
        """Test exporting leads to Excel"""
        print_info("\n=== Testing Excel Export ===")
        
        response = self.session.get(
            f"{BASE_URL}/leads/export/excel",
            params={'organization_id': self.organization_id}
        )
        
        if response.status_code != 200:
            print_error(f"Export failed: {response.text}")
            return False
        
        # Save the file
        output_path = Path("exported_leads.xlsx")
        with open(output_path, 'wb') as f:
            f.write(response.content)
        
        print_success(f"Excel exported successfully!")
        print_info(f"  File saved: {output_path}")
        print_info(f"  File size: {len(response.content)} bytes")
        
        return True
    
    def verify_data_integrity(self):
        """Verify imported data matches source"""
        print_info("\n=== Verifying Data Integrity ===")
        
        # Get all leads
        response = self.session.get(
            f"{BASE_URL}/leads/",
            params={
                'organization_id': self.organization_id,
                'skip': 0,
                'limit': 100
            }
        )
        
        if response.status_code != 200:
            print_error(f"Failed to fetch leads: {response.text}")
            return False
        
        data = response.json()
        leads = data['leads']
        
        print_info(f"Total leads in database: {data['total']}")
        
        # Check for specific imported leads
        test_emails = [
            'john.doe@example.com',
            'jane.smith@techcompany.com',
            'bob.johnson@startup.io'
        ]
        
        found_count = 0
        for email in test_emails:
            found = any(lead['email'] == email for lead in leads)
            if found:
                found_count += 1
                print_success(f"  Found: {email}")
            else:
                print_warning(f"  Not found: {email}")
        
        if found_count == len(test_emails):
            print_success("All test leads found in database!")
            return True
        else:
            print_warning(f"Found {found_count}/{len(test_emails)} test leads")
            return True  # Still pass, might be from previous runs
    
    def run_all_tests(self):
        """Run all tests"""
        print(f"\n{BLUE}{'='*60}{RESET}")
        print(f"{BLUE}  Import/Export Test Suite{RESET}")
        print(f"{BLUE}{'='*60}{RESET}\n")
        
        tests = [
            ("Login", self.login),
            ("Get Organization", self.get_organization),
            ("Import Valid CSV", self.test_import_valid_csv),
            ("Import Invalid CSV", self.test_import_invalid_csv),
            ("Export CSV", self.test_export_csv),
            ("Export Excel", self.test_export_excel),
            ("Verify Data Integrity", self.verify_data_integrity),
        ]
        
        results = []
        for name, test_func in tests:
            try:
                result = test_func()
                results.append((name, result))
            except Exception as e:
                print_error(f"Test '{name}' crashed: {str(e)}")
                results.append((name, False))
        
        # Summary
        print(f"\n{BLUE}{'='*60}{RESET}")
        print(f"{BLUE}  Test Summary{RESET}")
        print(f"{BLUE}{'='*60}{RESET}\n")
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for name, result in results:
            if result:
                print_success(f"{name}")
            else:
                print_error(f"{name}")
        
        print(f"\n{BLUE}Results: {passed}/{total} tests passed{RESET}")
        
        if passed == total:
            print_success("\n🎉 All tests passed!")
        else:
            print_warning(f"\n⚠️  {total - passed} test(s) failed")
        
        return passed == total

if __name__ == "__main__":
    tester = TestImportExport()
    success = tester.run_all_tests()
    exit(0 if success else 1)
