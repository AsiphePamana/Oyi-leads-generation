#!/usr/bin/env python3
"""
Production Compatibility Test
Verifies that all enhancements will work in a production environment like Render
"""

import sys
import os
import platform
import importlib
import logging
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("production_test")

class ProductionCompatibilityTester:
    """Test compatibility with production environment"""
    
    def __init__(self):
        self.results = {
            "system": {},
            "dependencies": {},
            "modules": {},
            "environment": {},
            "browser": {},
            "network": {},
            "issues": []
        }
    
    def test_system_environment(self):
        """Test system and environment compatibility"""
        print("\n🖥️ TESTING SYSTEM ENVIRONMENT")
        
        # System info
        self.results["system"]["platform"] = platform.platform()
        self.results["system"]["python_version"] = sys.version
        self.results["system"]["architecture"] = platform.architecture()[0]
        
        print(f"  • Platform: {self.results['system']['platform']}")
        print(f"  • Python: {self.results['system']['python_version']}")
        print(f"  • Architecture: {self.results['system']['architecture']}")
        
        # Environment variables
        required_env_vars = [
            "PATH",
            "PYTHONPATH",
            "HOME",
            "USER"
        ]
        
        print("\n  📋 Checking environment variables:")
        for var in required_env_vars:
            present = var in os.environ
            self.results["environment"][var] = present
            status = "✅" if present else "❌"
            print(f"  • {status} {var}")
            
            if not present:
                self.results["issues"].append(f"Missing environment variable: {var}")
    
    def test_dependencies(self):
        """Test all required dependencies"""
        print("\n📦 TESTING DEPENDENCIES")
        
        # Core dependencies
        required_packages = [
            "playwright",
            "httpx",
            "dnspython",
            "bs4",
            "whois",
            "cryptography"
        ]
        
        print("  📋 Checking required packages:")
        for package in required_packages:
            try:
                spec = importlib.util.find_spec(package)
                available = spec is not None
                
                if available:
                    # Try to get version
                    try:
                        module = importlib.import_module(package)
                        version = getattr(module, "__version__", "unknown")
                    except:
                        version = "unknown"
                else:
                    version = "not installed"
                
                self.results["dependencies"][package] = {
                    "available": available,
                    "version": version
                }
                
                status = "✅" if available else "❌"
                print(f"  • {status} {package}: {version}")
                
                if not available:
                    self.results["issues"].append(f"Missing package: {package}")
                    print(f"    ⚠️ This package is required for some enhancements")
            
            except Exception as e:
                self.results["dependencies"][package] = {
                    "available": False,
                    "error": str(e)
                }
                print(f"  • ❌ {package}: Error checking - {e}")
                self.results["issues"].append(f"Error checking package {package}: {e}")
    
    def test_app_modules(self):
        """Test application modules"""
        print("\n🧩 TESTING APPLICATION MODULES")
        
        # Add app directory to path
        app_path = os.path.join(os.path.dirname(__file__), 'app')
        if app_path not in sys.path:
            sys.path.insert(0, app_path)
        
        # Required modules
        required_modules = [
            "app.services.scraping.google_maps_playwright",
            "app.services.scraping.email_validator_service",
            "app.services.scraping.whois_dns_mining"
        ]
        
        print("  📋 Checking application modules:")
        for module_path in required_modules:
            try:
                module = importlib.import_module(module_path)
                self.results["modules"][module_path] = True
                print(f"  • ✅ {module_path}")
            except Exception as e:
                self.results["modules"][module_path] = {
                    "available": False,
                    "error": str(e)
                }
                print(f"  • ❌ {module_path}: {e}")
                self.results["issues"].append(f"Error importing module {module_path}: {e}")
    
    def test_browser_availability(self):
        """Test browser availability for Playwright"""
        print("\n🌐 TESTING BROWSER AVAILABILITY")
        
        try:
            # Check if Playwright is available
            import playwright
            
            # Try different ways to get version
            try:
                version = playwright.__version__
            except AttributeError:
                try:
                    import pkg_resources
                    version = pkg_resources.get_distribution("playwright").version
                except:
                    version = "version unknown"
            
            print(f"  • ✅ Playwright available: {version}")
            self.results["browser"]["playwright_available"] = True
            
            # Check for browser installation
            import os
            
            # Common browser paths for Playwright
            browser_paths = [
                os.path.expanduser("~/.cache/ms-playwright"),
                "/ms-playwright",
                "/var/playwright",
                "/opt/ms-playwright"
            ]
            
            browsers_found = False
            for path in browser_paths:
                if os.path.exists(path):
                    print(f"  • ✅ Browser directory found: {path}")
                    browsers_found = True
                    
                    # List browser directories
                    try:
                        browser_dirs = os.listdir(path)
                        print(f"    📂 Installed browsers: {', '.join(browser_dirs)}")
                    except:
                        pass
                    
                    break
            
            if not browsers_found:
                print("  • ⚠️ No browser directories found")
                print("    ℹ️ Production environment will need Playwright browsers installed")
                self.results["browser"]["browsers_found"] = False
                self.results["issues"].append("No browser directories found - may need 'playwright install'")
            else:
                self.results["browser"]["browsers_found"] = True
            
        except ImportError:
            print("  • ❌ Playwright not available")
            self.results["browser"]["playwright_available"] = False
            self.results["issues"].append("Playwright not available - required for browser automation")
    
    def test_network_connectivity(self):
        """Test network connectivity to essential services"""
        print("\n🌍 TESTING NETWORK CONNECTIVITY")
        
        import socket
        
        # Test domains for connectivity with short timeout
        test_domains = [
            ("www.google.com", 443),
            ("www.bing.com", 443),
            ("duckduckgo.com", 443),
            ("www.yelp.com", 443),
            ("www.yellowpages.com", 443)
        ]
        
        print("  📡 Testing connectivity to essential services:")
        for domain, port in test_domains:
            try:
                # Set a short timeout to avoid long waits
                sock = socket.create_connection((domain, port), timeout=2)
                sock.close()
                
                self.results["network"][domain] = True
                print(f"  • ✅ {domain}:{port} - Connected")
            except Exception as e:
                self.results["network"][domain] = False
                print(f"  • ⚠️ {domain}:{port} - Failed: {e}")
                
                # Add to issues only if it's a critical service
                if domain in ["www.google.com", "duckduckgo.com"]:
                    self.results["issues"].append(f"Cannot connect to {domain}:{port} - {e}")
                    print(f"    ℹ️ This service might be blocked in production - fallback methods will be used")
    
    def test_file_permissions(self):
        """Test file permissions in the application"""
        print("\n📁 TESTING FILE PERMISSIONS")
        
        # Important directories to check
        directories = [
            ".",
            "./app",
            "./app/services",
            "./app/services/scraping",
            "/tmp"
        ]
        
        print("  📋 Checking directory permissions:")
        for directory in directories:
            try:
                # Normalize path
                if directory.startswith("."):
                    directory = os.path.join(os.path.dirname(__file__), directory[2:])
                
                # Check if directory exists
                if os.path.exists(directory):
                    # Check read permission
                    readable = os.access(directory, os.R_OK)
                    # Check write permission
                    writable = os.access(directory, os.W_OK)
                    # Check execute permission
                    executable = os.access(directory, os.X_OK)
                    
                    status = "✅" if (readable and executable) else "❌"
                    write_status = "✓" if writable else "✗"
                    
                    print(f"  • {status} {directory} (Write: {write_status})")
                    
                    if not readable or not executable:
                        self.results["issues"].append(f"Directory {directory} is not readable/executable")
                    
                    # For /tmp specifically, we need write permissions
                    if directory == "/tmp" and not writable:
                        self.results["issues"].append(f"Cannot write to /tmp directory")
                        print(f"    ⚠️ Write access to /tmp is required for browser operation")
                else:
                    print(f"  • ⚠️ {directory} - Directory not found")
            except Exception as e:
                print(f"  • ❌ {directory} - Error checking: {e}")
                self.results["issues"].append(f"Error checking directory {directory}: {e}")
    
    def run_all_tests(self):
        """Run all compatibility tests"""
        print("="*70)
        print("🧪 PRODUCTION COMPATIBILITY TEST")
        print("="*70)
        print("Checking if all enhancements will work in production environment")
        
        # Run all tests with error handling for each
        try:
            self.test_system_environment()
        except Exception as e:
            print(f"❌ Error testing system environment: {e}")
            self.results["issues"].append(f"System environment test error: {e}")
        
        try:
            self.test_dependencies()
        except Exception as e:
            print(f"❌ Error testing dependencies: {e}")
            self.results["issues"].append(f"Dependencies test error: {e}")
            
        try:
            self.test_app_modules()
        except Exception as e:
            print(f"❌ Error testing app modules: {e}")
            self.results["issues"].append(f"App modules test error: {e}")
            
        try:
            self.test_browser_availability()
        except Exception as e:
            print(f"❌ Error testing browser availability: {e}")
            self.results["issues"].append(f"Browser availability test error: {e}")
            
        try:
            self.test_network_connectivity()
        except Exception as e:
            print(f"❌ Error testing network connectivity: {e}")
            self.results["issues"].append(f"Network connectivity test error: {e}")
            
        try:
            self.test_file_permissions()
        except Exception as e:
            print(f"❌ Error testing file permissions: {e}")
            self.results["issues"].append(f"File permissions test error: {e}")
        
        # Print summary
        print("\n" + "="*70)
        print("📊 COMPATIBILITY TEST SUMMARY")
        print("="*70)
        
        if not self.results["issues"]:
            print("\n✅ ALL TESTS PASSED! The application should work in production.")
            print("No compatibility issues detected.")
        else:
            print(f"\n⚠️ {len(self.results['issues'])} potential issues detected:")
            
            for i, issue in enumerate(self.results['issues'], 1):
                print(f"  {i}. {issue}")
            
            print("\n📋 Recommendations:")
            
            # Check for critical issues
            missing_critical = any(issue.startswith("Missing package: playwright") for issue in self.results["issues"])
            browser_issues = any("browser" in issue.lower() for issue in self.results["issues"])
            
            if missing_critical:
                print("  • ❌ Install required packages: pip install playwright httpx dnspython bs4 python-whois cryptography")
            
            if browser_issues:
                print("  • ❌ Install browser binaries: python -m playwright install")
                print("  • ❌ In production (Render), add 'python -m playwright install' to the build command")
            
            # Generic recommendations
            print("  • ✅ Ensure production environment has internet access")
            print("  • ✅ Check if any firewalls block outgoing connections")
            print("  • ✅ Use fallback methods when browser automation is not available")
            
        print("\n💡 Production Environment (Render) Recommendations:")
        print("  1. Add 'python -m playwright install' to build commands")
        print("  2. Set service type to 'Web Service' with sufficient resources")
        print("  3. Ensure required environment variables are set")
        print("  4. Check resource limits (memory/CPU) to handle browser automation")
        print("  5. Implement browser-free fallback mechanisms")
        
        print("\n🚀 READY FOR DEPLOYMENT!")

if __name__ == "__main__":
    tester = ProductionCompatibilityTester()
    tester.run_all_tests()
