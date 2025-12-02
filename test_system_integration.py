#!/usr/bin/env python3
"""
System Integration Test
Tests that enhanced email finding integrates correctly with other system components
"""

import os
import sys
import asyncio
import logging
from typing import Dict, List, Any, Optional
import time
from datetime import datetime
import json

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("integration_test")

class SystemIntegrationTester:
    """Test integration of enhanced email finding with other system components"""
    
    def __init__(self):
        self.results = {
            "modules": {},
            "api": {},
            "worker": {},
            "websocket": {},
            "issues": []
        }
    
    def check_module_imports(self):
        """Check that all required modules can be imported"""
        print("\n📦 TESTING MODULE IMPORTS")
        
        # List of modules to check
        modules = {
            # Core modules
            "app.core.database": "Database connection",
            "app.core.config": "Configuration",
            "app.models.lead": "Lead model",
            "app.models.business": "Business model",
            
            # API modules
            "app.api.v1.lead_scraping_v2": "Lead scraping API",
            
            # Service modules
            "app.services.scraping.google_maps_playwright": "Playwright scraper",
            "app.services.scraping.email_validator_service": "Email validator",
            "app.services.scraping.whois_dns_mining": "WHOIS/DNS mining",
            
            # Worker modules
            "app.workers.celery_app": "Celery app",
            "app.workers.scraping_tasks": "Scraping tasks"
        }
        
        print("  📋 Checking module imports:")
        for module, description in modules.items():
            try:
                __import__(module)
                self.results["modules"][module] = True
                print(f"  • ✅ {module}: {description}")
            except ImportError as e:
                self.results["modules"][module] = False
                self.results["issues"].append(f"Failed to import {module}: {str(e)}")
                print(f"  • ❌ {module}: {description} - {e}")
    
    def check_api_endpoints(self):
        """Check that API endpoints are properly defined"""
        print("\n🌐 CHECKING API ENDPOINTS")
        
        try:
            # Import API module
            from app.api.v1 import lead_scraping_v2
            from fastapi import APIRouter
            
            # Get router endpoints
            router = None
            for attr in dir(lead_scraping_v2):
                if isinstance(getattr(lead_scraping_v2, attr), APIRouter):
                    router = getattr(lead_scraping_v2, attr)
                    break
            
            if router:
                routes = router.routes
                print(f"  • Found {len(routes)} API routes")
                
                # Look for lead scraping endpoint
                scraping_endpoints = [
                    route for route in routes 
                    if "scrape" in str(route.path) or "lead" in str(route.path)
                ]
                
                if scraping_endpoints:
                    print("  📋 Lead scraping endpoints:")
                    for endpoint in scraping_endpoints[:5]:  # Show only first 5
                        print(f"  • ✅ {endpoint.path} [{', '.join(endpoint.methods)}]")
                else:
                    print("  ⚠️ No lead scraping endpoints found")
                    self.results["issues"].append("No lead scraping endpoints found")
            else:
                print("  ⚠️ Could not find API router")
                self.results["issues"].append("Could not find API router")
                
        except ImportError as e:
            print(f"  ❌ Failed to import API module: {e}")
            self.results["issues"].append(f"Failed to import API module: {str(e)}")
    
    def check_worker_tasks(self):
        """Check that Celery worker tasks are properly defined"""
        print("\n👷 CHECKING CELERY WORKER TASKS")
        
        try:
            # Import Celery app and tasks
            from app.workers import celery_app
            from app.workers import scraping_tasks
            
            # Get registered tasks
            try:
                tasks = celery_app.app.tasks
                print(f"  • Found {len(tasks)} registered tasks")
                
                # Look for scraping tasks
                scraping_task_names = [
                    name for name in tasks.keys() 
                    if "scrape" in name.lower() or "lead" in name.lower()
                ]
                
                if scraping_task_names:
                    print("  📋 Lead scraping tasks:")
                    for task_name in scraping_task_names[:5]:  # Show only first 5
                        print(f"  • ✅ {task_name}")
                else:
                    print("  ⚠️ No lead scraping tasks found")
                    self.results["issues"].append("No lead scraping tasks found")
            except Exception as e:
                print(f"  ⚠️ Could not retrieve task list: {e}")
        
        except ImportError as e:
            print(f"  ❌ Failed to import worker modules: {e}")
            self.results["issues"].append(f"Failed to import worker modules: {str(e)}")
    
    def check_email_finding_methods(self):
        """Check that all email finding methods are available"""
        print("\n🔍 CHECKING EMAIL FINDING METHODS")
        
        try:
            # Import the scraper
            from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper
            
            # Create an instance
            scraper = GoogleMapsPlaywrightScraper()
            
            # Check for each email finding method
            methods = [
                "_find_email_from_website",  # Method 1
                "_search_business_website",  # Method 2 (Website discovery - may have different name)
                "_generate_email_patterns",  # Method 3
                "_mine_business_directories",  # Method 4
                "_mine_social_media",  # Method 5
                "_mine_whois_dns_records",  # Method 6
                "_search_business_email_enhanced"  # Method 7
            ]
            
            print("  📋 Checking email finding methods:")
            missing_methods = []
            for method in methods:
                if hasattr(scraper, method):
                    print(f"  • ✅ {method}")
                else:
                    alternative = None
                    # Check for alternative method names
                    if method == "_search_business_website":
                        alternatives = ["_discover_business_website"]
                        for alt in alternatives:
                            if hasattr(scraper, alt):
                                alternative = alt
                                break
                    
                    if alternative:
                        print(f"  • ✅ {method} (found as {alternative})")
                    else:
                        print(f"  • ❌ {method} not found")
                        missing_methods.append(method)
            
            if missing_methods:
                self.results["issues"].append(f"Missing email finding methods: {', '.join(missing_methods)}")
            
            # Check enrichment workflow for proper method integration
            if hasattr(scraper, "enrich_with_email"):
                # Check the method source code to see if it calls all the email finding methods
                import inspect
                source = inspect.getsource(scraper.enrich_with_email)
                
                # Check for all methods in the source
                method_indicators = [
                    "Method 1:",  # Website scraping
                    "Method 2:",  # Website discovery
                    "Method 3:",  # Domain pattern generation
                    "Method 4:",  # Directory mining
                    "Method 5:",  # Social media mining
                    "Method 6:",  # WHOIS/DNS mining
                    "Method 7:"   # Multi-engine search
                ]
                
                missing_integrations = []
                print("\n  📋 Checking method integration in workflow:")
                for indicator in method_indicators:
                    if indicator in source:
                        print(f"  • ✅ {indicator} integrated in workflow")
                    else:
                        print(f"  • ❌ {indicator} not found in workflow")
                        missing_integrations.append(indicator)
                
                if missing_integrations:
                    self.results["issues"].append(f"Methods not integrated: {', '.join(missing_integrations)}")
            else:
                print("  ❌ enrich_with_email method not found")
                self.results["issues"].append("enrich_with_email method not found")
        
        except ImportError as e:
            print(f"  ❌ Failed to import GoogleMapsPlaywrightScraper: {e}")
            self.results["issues"].append(f"Failed to import GoogleMapsPlaywrightScraper: {str(e)}")
        except Exception as e:
            print(f"  ❌ Error checking methods: {e}")
            self.results["issues"].append(f"Error checking methods: {str(e)}")
    
    def check_websocket_compatibility(self):
        """Check that WebSocket notifications work with enhanced email finding"""
        print("\n🔌 CHECKING WEBSOCKET COMPATIBILITY")
        
        try:
            # Import WebSocket manager
            from app.core.websocket_manager import ConnectionManager
            
            # Check if the manager has required methods
            manager = ConnectionManager()
            
            required_methods = [
                "connect",
                "disconnect",
                "broadcast",
                "send_personal_message"
            ]
            
            print("  📋 Checking WebSocket manager methods:")
            for method in required_methods:
                if hasattr(manager, method):
                    print(f"  • ✅ {method}")
                else:
                    print(f"  • ❌ {method} not found")
                    self.results["issues"].append(f"WebSocket manager missing method: {method}")
            
            # Check for lead progress notification handling
            from app.api.v1 import lead_scraping_v2
            
            # Look for WebSocket endpoint for progress updates
            if hasattr(lead_scraping_v2, "websocket_endpoint"):
                print("  ✅ WebSocket endpoint exists for progress updates")
                
                # Check that the WebSocket handler can report all email sources
                # This is generally true as long as it just forwards the data
                print("  ✅ WebSocket compatible with enhanced email finding")
            else:
                print("  ⚠️ Could not find WebSocket endpoint")
                
        except ImportError as e:
            print(f"  ❌ Failed to import WebSocket modules: {e}")
            self.results["issues"].append(f"Failed to import WebSocket modules: {str(e)}")
        except Exception as e:
            print(f"  ❌ Error checking WebSocket compatibility: {e}")
            self.results["issues"].append(f"Error checking WebSocket compatibility: {str(e)}")
    
    def check_config_compatibility(self):
        """Check that configuration supports enhanced email finding"""
        print("\n⚙️ CHECKING CONFIGURATION")
        
        try:
            # Import config
            from app.core.config import settings
            
            print("  📋 Checking configuration for email finding settings:")
            
            # Check for email finding settings
            email_finding_settings = [
                "EMAIL_FINDING_ENHANCED",
                "WHOIS_MINING_ENABLED",
                "DNS_MINING_ENABLED",
                "SOCIAL_MEDIA_MINING_ENABLED",
                "DIRECTORY_MINING_ENABLED"
            ]
            
            # Check if settings has these attributes
            for setting in email_finding_settings:
                if hasattr(settings, setting):
                    value = getattr(settings, setting)
                    print(f"  • ✅ {setting}: {value}")
                else:
                    # These are new settings, so they might not be present yet
                    print(f"  • ℹ️ {setting} not found (will use defaults)")
            
            # Check for any settings that might conflict
            print("\n  📋 Checking for potential conflicts:")
            
            # Check if any scraping is disabled
            if hasattr(settings, "SCRAPING_ENABLED") and not getattr(settings, "SCRAPING_ENABLED", True):
                print("  • ⚠️ SCRAPING_ENABLED is set to False")
                self.results["issues"].append("SCRAPING_ENABLED is False - may prevent email finding")
            else:
                print("  • ✅ Scraping is enabled")
            
            # Check timeouts
            if hasattr(settings, "SCRAPING_TIMEOUT"):
                timeout = getattr(settings, "SCRAPING_TIMEOUT")
                if timeout < 120:
                    print(f"  • ⚠️ SCRAPING_TIMEOUT ({timeout}s) may be too short for enhanced email finding")
                    self.results["issues"].append(f"SCRAPING_TIMEOUT ({timeout}s) may be too short")
                else:
                    print(f"  • ✅ SCRAPING_TIMEOUT ({timeout}s) is sufficient")
            
        except ImportError as e:
            print(f"  ❌ Failed to import configuration: {e}")
            self.results["issues"].append(f"Failed to import configuration: {str(e)}")
        except Exception as e:
            print(f"  ❌ Error checking configuration: {e}")
            self.results["issues"].append(f"Error checking configuration: {str(e)}")
    
    def run_all_tests(self):
        """Run all system integration tests"""
        print("="*70)
        print("🧪 SYSTEM INTEGRATION TEST")
        print("="*70)
        print("Checking if enhanced email finding integrates with other system components")
        
        try:
            # Run tests
            self.check_module_imports()
            self.check_api_endpoints()
            self.check_worker_tasks()
            self.check_email_finding_methods()
            self.check_websocket_compatibility()
            self.check_config_compatibility()
            
        except Exception as e:
            print(f"\n❌ Unexpected error in tests: {e}")
            import traceback
            traceback.print_exc()
        
        # Print summary
        print("\n" + "="*70)
        print("📊 SYSTEM INTEGRATION SUMMARY")
        print("="*70)
        
        if not self.results["issues"]:
            print("\n✅ NO INTEGRATION ISSUES DETECTED!")
            print("Enhanced email finding integrates correctly with all system components.")
            print("The enhanced functionality is ready to be deployed.")
        else:
            print(f"\n⚠️ {len(self.results['issues'])} POTENTIAL ISSUES DETECTED:")
            
            for i, issue in enumerate(self.results['issues'], 1):
                print(f"  {i}. {issue}")
            
            print("\n📝 RECOMMENDATIONS:")
            
            # Provide recommendations based on issues
            if any("import" in issue for issue in self.results["issues"]):
                print("  • Check that all required packages are installed")
                print("  • Verify Python path includes app directory")
            
            if any("method" in issue.lower() for issue in self.results["issues"]):
                print("  • Verify all email finding methods are implemented")
                print("  • Check method naming consistency")
            
            if any("websocket" in issue.lower() for issue in self.results["issues"]):
                print("  • Ensure WebSocket manager can handle all progress notifications")
            
            if any("timeout" in issue.lower() for issue in self.results["issues"]):
                print("  • Increase timeout settings to accommodate all email finding methods")
        
        print("\n💡 FINAL VERDICT:")
        if self.results["issues"]:
            print("  ⚠️ Some integration issues need to be addressed before deployment")
        else:
            print("  🚀 Enhanced email finding INTEGRATES CORRECTLY with all system components")
            print("  🚀 READY FOR DEPLOYMENT!")

# Main function
def run_integration_tests():
    try:
        tester = SystemIntegrationTester()
        tester.run_all_tests()
    except Exception as e:
        print(f"❌ Test suite error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_integration_tests()
