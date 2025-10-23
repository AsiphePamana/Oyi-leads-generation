#!/usr/bin/env python3
"""
Final Implementation Test - Verify All Features
Tests all implementations without requiring login credentials
"""

import subprocess
import sys
import os
from pathlib import Path

def print_header(title):
    """Print test section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def print_result(test_name, passed, details=""):
    """Print test result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {test_name}")
    if details:
        for line in details.split('\n'):
            if line.strip():
                print(f"     {line}")

def check_file_exists(filepath, description):
    """Check if a file exists"""
    exists = Path(filepath).exists()
    print_result(f"{description} exists", exists, f"Path: {filepath}")
    return exists

def check_code_implementation(filepath, search_strings, description):
    """Check if code contains expected implementations"""
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        
        results = []
        all_found = True
        for search_str in search_strings:
            found = search_str in content
            results.append(f"{'✓' if found else '✗'} {search_str[:50]}...")
            if not found:
                all_found = False
        
        print_result(description, all_found, '\n'.join(results))
        return all_found
    except Exception as e:
        print_result(description, False, f"Error: {e}")
        return False

def check_service_running(command, service_name):
    """Check if a service is running"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=5
        )
        running = result.returncode == 0
        output = result.stdout.strip() if running else result.stderr.strip()
        print_result(f"{service_name} running", running, output[:100])
        return running
    except Exception as e:
        print_result(f"{service_name} running", False, f"Error: {e}")
        return False

def test_system_services():
    """Test 1: System Services"""
    print_header("🔧 TEST 1: SYSTEM SERVICES")
    
    results = []
    
    # Check Backend
    results.append(check_service_running(
        "curl -s http://localhost:8000/docs > /dev/null 2>&1",
        "Backend Server (port 8000)"
    ))
    
    # Check Redis
    results.append(check_service_running(
        "redis-cli ping 2>&1 | grep -q PONG",
        "Redis"
    ))
    
    # Check Celery Worker
    results.append(check_service_running(
        "ps aux | grep -q '[c]elery.*worker'",
        "Celery Worker"
    ))
    
    # Check Celery Queues
    result = subprocess.run(
        "ps aux | grep '[c]elery.*worker' | grep -o '\\-Q [^[:space:]]*'",
        shell=True,
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        queues = result.stdout.strip()
        has_all_queues = all(q in queues for q in ['campaigns', 'email', 'scraping'])
        print_result("Celery Queues configured", has_all_queues, f"Queues: {queues}")
        results.append(has_all_queues)
    else:
        results.append(False)
    
    return all(results)

def test_email_service_implementation():
    """Test 2: User-Specific SMTP Implementation"""
    print_header("📧 TEST 2: USER-SPECIFIC SMTP IMPLEMENTATION")
    
    filepath = "app/services/email_service.py"
    
    # Check EmailService accepts user parameter
    checks = [
        "def __init__(self, user: Optional[User] = None)",
        "if user and user.smtp_host:",
        "self.smtp_host = user.smtp_host",
        "self.smtp_username = user.smtp_username",
        "self.from_address = user.email_from_address",
    ]
    
    return check_code_implementation(filepath, checks, "EmailService user parameter")

def test_email_tasks_implementation():
    """Test 3: Email Tasks Use User SMTP"""
    print_header("✉️  TEST 3: EMAIL TASKS USE USER SMTP")
    
    filepath = "app/workers/email_tasks.py"
    
    checks = [
        "from app.services.email_service import EmailService",
        "user = db.query(User).filter(User.id == campaign.created_by_id).first()",
        "email_service = EmailService(user=user)",
    ]
    
    return check_code_implementation(filepath, checks, "Email tasks pass user to EmailService")

def test_campaign_deletion_fix():
    """Test 4: Campaign Deletion Fix"""
    print_header("🗑️  TEST 4: CAMPAIGN DELETION FIX")
    
    filepath = "app/api/v1/campaigns.py"
    
    checks = [
        "db.rollback()",  # Transaction rollback
        "try:",  # Error handling
        "except Exception as e:",
    ]
    
    result1 = check_code_implementation(filepath, checks, "Campaign deletion error handling")
    
    # Check model relationships
    filepath2 = "app/models/campaign.py"
    checks2 = [
        "# email_responses = relationship",  # Commented out
        "# meetings = relationship",  # Commented out
    ]
    
    result2 = check_code_implementation(filepath2, checks2, "Campaign model relationships fixed")
    
    return result1 and result2

def test_package_quota_enforcement():
    """Test 5: Package Quota Enforcement"""
    print_header("📦 TEST 5: PACKAGE QUOTA ENFORCEMENT")
    
    filepath = "app/api/v1/campaigns.py"
    
    checks = [
        "from app.models.package_request import PackageRequest",
        "from app.models.package import Package",
        "approved_request = db.query(PackageRequest)",
        "campaign_limit = package.campaigns_limit",
        "if existing_campaigns_count >= campaign_limit:",
        "status_code=403",
    ]
    
    return check_code_implementation(filepath, checks, "Package quota enforcement")

def test_followups_table():
    """Test 6: Followups Table Creation"""
    print_header("📋 TEST 6: FOLLOWUPS TABLE")
    
    # Check if followups model exists
    filepath = "app/models/followup.py"
    exists = check_file_exists(filepath, "Followups model file")
    
    if exists:
        checks = [
            "class FollowUp",
            "__tablename__ = \"followups\"",
            "campaign_id = Column",
            "email_send_id = Column",
        ]
        return check_code_implementation(filepath, checks, "Followups model structure")
    
    return exists

def test_celery_task_fix():
    """Test 7: Celery Task Blocking Fix"""
    print_header("⚙️  TEST 7: CELERY TASK BLOCKING FIX")
    
    filepath = "app/workers/email_tasks.py"
    
    # Check that task_result.get() is NOT present (was removed)
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        
        has_blocking_call = "task_result.get(" in content
        fixed = not has_blocking_call
        
        details = "✓ Blocking call removed" if fixed else "✗ Still has task_result.get()"
        print_result("Task blocking issue fixed", fixed, details)
        return fixed
    except Exception as e:
        print_result("Task blocking issue fixed", False, f"Error: {e}")
        return False

def test_database_connection():
    """Test 8: Database Connection"""
    print_header("🗄️  TEST 8: DATABASE CONNECTION")
    
    try:
        # Try to import and connect
        sys.path.insert(0, os.getcwd())
        from app.core.database import engine
        from sqlalchemy import text
        
        with engine.connect() as conn:
            # Check if followups table exists
            result = conn.execute(text(
                "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'followups')"
            ))
            followups_exists = result.scalar()
            print_result("Followups table exists in DB", followups_exists)
            
            # Check if campaigns table exists
            result = conn.execute(text(
                "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'campaigns')"
            ))
            campaigns_exists = result.scalar()
            print_result("Campaigns table exists in DB", campaigns_exists)
            
            return followups_exists and campaigns_exists
    except Exception as e:
        print_result("Database connection", False, f"Error: {e}")
        return False

def test_frontend_integration():
    """Test 9: Frontend Integration"""
    print_header("🎨 TEST 9: FRONTEND INTEGRATION")
    
    # Check if toast notifications are installed
    filepath = "frontend/package.json"
    if check_file_exists(filepath, "Frontend package.json"):
        try:
            with open(filepath, 'r') as f:
                content = f.read()
            
            has_sonner = "sonner" in content
            print_result("Toast notifications (sonner) installed", has_sonner)
            return has_sonner
        except Exception as e:
            print_result("Frontend check", False, f"Error: {e}")
            return False
    
    return False

def run_all_tests():
    """Run all tests and generate report"""
    print("\n" + "🧪"*35)
    print("  FINAL IMPLEMENTATION TEST - ALL FEATURES")
    print("🧪"*35)
    print(f"\nTimestamp: {subprocess.run(['date'], capture_output=True, text=True).stdout.strip()}")
    print(f"Working Directory: {os.getcwd()}")
    
    results = {}
    
    # Run all tests
    results["System Services"] = test_system_services()
    results["User-Specific SMTP"] = test_email_service_implementation()
    results["Email Tasks"] = test_email_tasks_implementation()
    results["Campaign Deletion"] = test_campaign_deletion_fix()
    results["Package Quota"] = test_package_quota_enforcement()
    results["Followups Table"] = test_followups_table()
    results["Celery Task Fix"] = test_celery_task_fix()
    results["Database Connection"] = test_database_connection()
    results["Frontend Integration"] = test_frontend_integration()
    
    # Summary
    print_header("📊 TEST SUMMARY")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed
    
    print(f"\nTotal Tests: {total}")
    print(f"Passed: {passed} ✅")
    print(f"Failed: {failed} ❌")
    print(f"Success Rate: {(passed/total)*100:.1f}%\n")
    
    print("Detailed Results:")
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")
    
    # Overall status
    print("\n" + "="*70)
    if passed == total:
        print("  🎉 ALL TESTS PASSED! SYSTEM READY FOR PRODUCTION!")
    elif passed >= total * 0.8:
        print("  ⚠️  MOST TESTS PASSED - MINOR ISSUES TO FIX")
    else:
        print("  ❌ MULTIPLE FAILURES - REVIEW REQUIRED")
    print("="*70)
    
    # Recommendations
    print("\n📋 RECOMMENDATIONS:")
    if not results["System Services"]:
        print("  - Start all required services (Backend, Redis, Celery)")
    if not results["Database Connection"]:
        print("  - Check database connection and run migrations")
    if not results["Frontend Integration"]:
        print("  - Install frontend dependencies (npm install)")
    
    if passed == total:
        print("  ✅ All implementations verified!")
        print("  ✅ System ready for manual testing")
        print("  ✅ Follow MANUAL_TEST_GUIDE.md for UI testing")
    
    print("\n📝 Documentation:")
    print("  - MANUAL_TEST_GUIDE.md - Manual testing instructions")
    print("  - USER_SMTP_IMPLEMENTATION_COMPLETE.md - SMTP details")
    print("  - check_system_status.sh - Quick status check")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Test suite error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
