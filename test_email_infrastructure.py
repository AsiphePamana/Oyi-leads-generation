#!/usr/bin/env python3
"""
Email Infrastructure Test Script
Tests SMTP configuration, Celery tasks, and email sending functionality
"""

import sys
import time
from app.core.config import settings
from app.services.email_service import email_service
from app.core.celery_app import celery_app

# Color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_header(text):
    print(f"\n{BOLD}{BLUE}{'='*60}{RESET}")
    print(f"{BOLD}{BLUE}{text:^60}{RESET}")
    print(f"{BOLD}{BLUE}{'='*60}{RESET}\n")

def print_success(text):
    print(f"{GREEN}✓{RESET} {text}")

def print_error(text):
    print(f"{RED}✗{RESET} {text}")

def print_warning(text):
    print(f"{YELLOW}⚠{RESET}  {text}")

def print_info(text):
    print(f"{BLUE}ℹ{RESET}  {text}")


class EmailInfrastructureTest:
    """Test email infrastructure components"""
    
    def __init__(self):
        self.results = {
            "redis": False,
            "smtp_config": False,
            "smtp_connection": False,
            "celery_worker": False,
            "email_service": False
        }
    
    def test_redis_connection(self):
        """Test Redis connection"""
        print_info("Testing Redis connection...")
        
        try:
            import redis
            r = redis.from_url(settings.REDIS_URL)
            r.ping()
            print_success(f"Redis connected: {settings.REDIS_URL}")
            self.results["redis"] = True
            return True
        except Exception as e:
            print_error(f"Redis connection failed: {str(e)}")
            print_warning("Start Redis with: redis-server")
            return False
    
    def test_smtp_configuration(self):
        """Test SMTP configuration"""
        print_info("Checking SMTP configuration...")
        
        config_items = {
            "SMTP Host": settings.SMTP_HOST,
            "SMTP Port": settings.SMTP_PORT,
            "SMTP Username": settings.SMTP_USERNAME,
            "SMTP Password": "***" if settings.SMTP_PASSWORD else "",
            "From Address": settings.EMAIL_FROM_ADDRESS or settings.SMTP_USERNAME,
            "From Name": settings.EMAIL_FROM_NAME,
            "Use TLS": settings.SMTP_USE_TLS,
            "Use SSL": settings.SMTP_USE_SSL,
        }
        
        all_configured = True
        for key, value in config_items.items():
            if value and value != "":
                print_success(f"{key}: {value}")
            else:
                print_error(f"{key}: NOT CONFIGURED")
                all_configured = False
        
        if all_configured:
            print_success("SMTP configuration complete")
            self.results["smtp_config"] = True
        else:
            print_error("SMTP configuration incomplete")
            print_warning("Update .env file with SMTP settings")
        
        return all_configured
    
    def test_smtp_connection(self):
        """Test SMTP server connection"""
        print_info("Testing SMTP connection...")
        
        if not email_service.validate_email_config():
            print_error("Email configuration is invalid")
            return False
        
        result = email_service.test_email_connection()
        
        if result["success"]:
            print_success("SMTP connection successful")
            self.results["smtp_connection"] = True
            return True
        else:
            print_error(f"SMTP connection failed: {result.get('error', 'Unknown error')}")
            print_warning("Common issues:")
            print_warning("  - Gmail: Use App Password (not account password)")
            print_warning("  - Enable 2FA and generate App Password")
            print_warning("  - Check firewall/network settings")
            return False
    
    def test_celery_worker(self):
        """Test Celery worker availability"""
        print_info("Checking Celery worker...")
        
        try:
            # Check if Celery is configured
            print_success(f"Celery broker: {celery_app.conf.broker_url}")
            print_success(f"Celery backend: {celery_app.conf.result_backend}")
            
            # Try to inspect active workers
            inspect = celery_app.control.inspect()
            active_workers = inspect.active()
            
            if active_workers:
                print_success(f"Active Celery workers: {len(active_workers)}")
                for worker_name in active_workers.keys():
                    print_success(f"  - {worker_name}")
                self.results["celery_worker"] = True
                return True
            else:
                print_warning("No active Celery workers found")
                print_info("Start worker with: python celery_worker.py")
                return False
                
        except Exception as e:
            print_error(f"Celery check failed: {str(e)}")
            print_info("Start worker with: python celery_worker.py")
            return False
    
    def test_email_service(self):
        """Test email service initialization"""
        print_info("Testing email service...")
        
        try:
            # Check email service configuration
            if email_service.validate_email_config():
                print_success("Email service initialized")
                print_success(f"  From: {email_service.from_name} <{email_service.from_address}>")
                print_success(f"  Reply-To: {email_service.reply_to}")
                print_success(f"  Tracking: {'Enabled' if email_service.tracking_enabled else 'Disabled'}")
                self.results["email_service"] = True
                return True
            else:
                print_error("Email service configuration invalid")
                return False
        except Exception as e:
            print_error(f"Email service test failed: {str(e)}")
            return False
    
    def test_email_tasks(self):
        """Test email task registration"""
        print_info("Checking email tasks...")
        
        try:
            registered_tasks = celery_app.tasks
            email_tasks = [task for task in registered_tasks if 'email' in task.lower()]
            
            if email_tasks:
                print_success(f"Found {len(email_tasks)} email tasks:")
                for task in email_tasks:
                    print_success(f"  - {task}")
                return True
            else:
                print_warning("No email tasks found")
                return False
        except Exception as e:
            print_error(f"Task check failed: {str(e)}")
            return False
    
    def print_summary(self):
        """Print test summary"""
        print_header("Test Summary")
        
        total = len(self.results)
        passed = sum(1 for v in self.results.values() if v)
        
        for test_name, result in self.results.items():
            status = f"{GREEN}✓ PASS{RESET}" if result else f"{RED}✗ FAIL{RESET}"
            print(f"{status}  {test_name.replace('_', ' ').title()}")
        
        print(f"\n{BOLD}Results: {passed}/{total} tests passed{RESET}")
        
        if passed == total:
            print(f"\n{GREEN}{BOLD}🎉 All tests passed! Email infrastructure is ready!{RESET}")
            return True
        else:
            print(f"\n{YELLOW}{BOLD}⚠️  Some tests failed. See errors above.{RESET}")
            return False
    
    def print_next_steps(self):
        """Print next steps based on test results"""
        print_header("Next Steps")
        
        if not self.results["redis"]:
            print_info("1. Start Redis:")
            print("   redis-server")
        
        if not self.results["smtp_config"] or not self.results["smtp_connection"]:
            print_info("2. Configure SMTP in .env file:")
            print("   SMTP_HOST=smtp.gmail.com")
            print("   SMTP_PORT=587")
            print("   SMTP_USERNAME=your-email@gmail.com")
            print("   SMTP_PASSWORD=your-app-password")
            print("   SMTP_USE_TLS=true")
            print()
            print_info("   For Gmail:")
            print("   - Enable 2FA on your Google account")
            print("   - Generate App Password: https://myaccount.google.com/apppasswords")
            print("   - Use App Password in SMTP_PASSWORD")
        
        if not self.results["celery_worker"]:
            print_info("3. Start Celery worker:")
            print("   python celery_worker.py")
        
        if all(self.results.values()):
            print_success("All systems operational! You can now:")
            print("   1. Create email templates")
            print("   2. Set up email campaigns")
            print("   3. Send test emails")
            print()
            print_info("Test email sending with:")
            print("   python test_send_email.py")
    
    def run_all_tests(self):
        """Run all infrastructure tests"""
        print_header("Email Infrastructure Test Suite")
        
        # Run tests in order
        self.test_redis_connection()
        print()
        
        self.test_smtp_configuration()
        print()
        
        if self.results["smtp_config"]:
            self.test_smtp_connection()
            print()
        
        self.test_celery_worker()
        print()
        
        self.test_email_service()
        print()
        
        self.test_email_tasks()
        print()
        
        # Print summary
        all_passed = self.print_summary()
        print()
        
        # Print next steps
        self.print_next_steps()
        
        return all_passed


def main():
    """Main test function"""
    tester = EmailInfrastructureTest()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
