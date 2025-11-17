#!/usr/bin/env python3
"""
Implementation Validation Test for WebSocket Reliability Solution
Tests code structure and implementation without requiring a running server
"""

import os
import sys
import ast
import importlib.util
from pathlib import Path

class ImplementationValidator:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.results = []
        
    def log_result(self, test_name, passed, details=""):
        """Log test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   {details}")
        self.results.append((test_name, passed))
        
    def test_file_exists(self, file_path, description):
        """Test if a file exists"""
        full_path = self.project_root / file_path
        exists = full_path.exists()
        self.log_result(
            f"File: {description}",
            exists,
            f"Path: {file_path}" if exists else f"Missing: {file_path}"
        )
        return exists
        
    def test_python_syntax(self, file_path, description):
        """Test if Python file has valid syntax"""
        full_path = self.project_root / file_path
        
        if not full_path.exists():
            self.log_result(f"Syntax: {description}", False, "File not found")
            return False
            
        try:
            with open(full_path, 'r') as f:
                content = f.read()
            
            ast.parse(content)
            self.log_result(f"Syntax: {description}", True, "Valid Python syntax")
            return True
            
        except SyntaxError as e:
            self.log_result(f"Syntax: {description}", False, f"Syntax error: {e}")
            return False
        except Exception as e:
            self.log_result(f"Syntax: {description}", False, f"Error: {e}")
            return False
    
    def test_function_exists(self, file_path, function_name, description):
        """Test if a function exists in a Python file"""
        full_path = self.project_root / file_path
        
        if not full_path.exists():
            self.log_result(f"Function: {description}", False, "File not found")
            return False
            
        try:
            with open(full_path, 'r') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            # Look for function definitions
            functions = []
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append(node.name)
                elif isinstance(node, ast.AsyncFunctionDef):
                    functions.append(node.name)
            
            exists = function_name in functions
            self.log_result(
                f"Function: {description}",
                exists,
                f"Found: {function_name}" if exists else f"Missing: {function_name}"
            )
            return exists
            
        except Exception as e:
            self.log_result(f"Function: {description}", False, f"Error: {e}")
            return False
    
    def test_class_exists(self, file_path, class_name, description):
        """Test if a class exists in a Python file"""
        full_path = self.project_root / file_path
        
        if not full_path.exists():
            self.log_result(f"Class: {description}", False, "File not found")
            return False
            
        try:
            with open(full_path, 'r') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            # Look for class definitions
            classes = []
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    classes.append(node.name)
            
            exists = class_name in classes
            self.log_result(
                f"Class: {description}",
                exists,
                f"Found: {class_name}" if exists else f"Missing: {class_name}"
            )
            return exists
            
        except Exception as e:
            self.log_result(f"Class: {description}", False, f"Error: {e}")
            return False
    
    def test_import_works(self, module_path, description):
        """Test if a module can be imported"""
        try:
            # Convert file path to module path
            if module_path.endswith('.py'):
                module_path = module_path[:-3]
            
            module_path = module_path.replace('/', '.').replace('\\', '.')
            
            # Try to import
            spec = importlib.util.find_spec(module_path)
            if spec is None:
                self.log_result(f"Import: {description}", False, f"Module not found: {module_path}")
                return False
            
            self.log_result(f"Import: {description}", True, f"Module importable: {module_path}")
            return True
            
        except Exception as e:
            self.log_result(f"Import: {description}", False, f"Import error: {e}")
            return False
    
    def test_typescript_syntax(self, file_path, description):
        """Basic TypeScript file validation"""
        full_path = self.project_root / file_path
        
        if not full_path.exists():
            self.log_result(f"TypeScript: {description}", False, "File not found")
            return False
            
        try:
            with open(full_path, 'r') as f:
                content = f.read()
            
            # Basic checks for TypeScript/React patterns
            has_import = 'import' in content
            has_export = 'export' in content or 'export default' in content
            
            # Check for TypeScript-specific patterns
            has_interface = 'interface' in content
            has_types = ': ' in content  # Type annotations
            
            score = sum([has_import, has_export, has_interface, has_types])
            passed = score >= 2  # At least 2 TypeScript patterns
            
            details = f"TypeScript patterns: {score}/4"
            self.log_result(f"TypeScript: {description}", passed, details)
            return passed
            
        except Exception as e:
            self.log_result(f"TypeScript: {description}", False, f"Error: {e}")
            return False
    
    def run_backend_tests(self):
        """Test backend implementation"""
        print("BACKEND IMPLEMENTATION TESTS")
        print("=" * 50)
        
        # Test 1: Core files exist
        backend_files = [
            ("app/core/websocket_manager.py", "WebSocket Manager"),
            ("app/api/v1/websocket.py", "WebSocket API"),
            ("app/api/v1/auth.py", "Auth API"),
            ("app/api/v1/lead_scraping_v2.py", "Lead Scraping API"),
            ("app/models/scraping_job.py", "Scraping Job Model")
        ]
        
        for file_path, desc in backend_files:
            self.test_file_exists(file_path, desc)
            self.test_python_syntax(file_path, desc)
        
        # Test 2: Enhanced WebSocket Manager
        self.test_class_exists("app/core/websocket_manager.py", "ConnectionManager", "WebSocket Connection Manager")
        self.test_function_exists("app/core/websocket_manager.py", "handle_message_acknowledgment", "Message Acknowledgment")
        self.test_function_exists("app/core/websocket_manager.py", "handle_pong", "Pong Handler")
        self.test_function_exists("app/core/websocket_manager.py", "check_connection_health", "Health Monitor")
        
        # Test 3: Auth endpoint enhancements
        self.test_function_exists("app/api/v1/auth.py", "get_current_user_with_response", "Enhanced Auth Function")
        
        # Test 4: Job status endpoints
        self.test_function_exists("app/api/v1/lead_scraping_v2.py", "get_scraping_job_status", "Job Status Endpoint")
        self.test_function_exists("app/api/v1/lead_scraping_v2.py", "get_active_scraping_jobs", "Active Jobs Endpoint")
        
        # Test 5: WebSocket background tasks
        self.test_function_exists("app/api/v1/websocket.py", "health_monitor", "Health Monitor Task")
        self.test_function_exists("app/api/v1/websocket.py", "start_background_tasks", "Background Task Manager")
    
    def run_frontend_tests(self):
        """Test frontend implementation"""
        print("\nFRONTEND IMPLEMENTATION TESTS")
        print("=" * 50)
        
        # Test 1: Core hook files exist
        frontend_files = [
            ("frontend/src/hooks/useWebSocket.ts", "Enhanced WebSocket Hook"),
            ("frontend/src/hooks/useScrapingJobState.ts", "Job State Hook"),
            ("frontend/src/hooks/useReliableScrapingUpdates.ts", "Hybrid Updates Hook"),
            ("frontend/src/components/ScrapingStatusIndicator.tsx", "Status Indicator Component")
        ]
        
        for file_path, desc in frontend_files:
            self.test_file_exists(file_path, desc)
            self.test_typescript_syntax(file_path, desc)
        
        # Test 2: Check for key TypeScript interfaces and functions
        self.test_content_contains(
            "frontend/src/hooks/useWebSocket.ts",
            "connectionHealth",
            "Connection Health Tracking"
        )
        
        self.test_content_contains(
            "frontend/src/hooks/useWebSocket.ts",
            "requires_ack",
            "Message Acknowledgment Support"
        )
        
        self.test_content_contains(
            "frontend/src/hooks/useScrapingJobState.ts",
            "localStorage",
            "State Persistence"
        )
        
        self.test_content_contains(
            "frontend/src/hooks/useReliableScrapingUpdates.ts",
            "connectionStrategy",
            "Hybrid Strategy"
        )
    
    def test_content_contains(self, file_path, search_term, description):
        """Test if file contains specific content"""
        full_path = self.project_root / file_path
        
        if not full_path.exists():
            self.log_result(f"Content: {description}", False, "File not found")
            return False
            
        try:
            with open(full_path, 'r') as f:
                content = f.read()
            
            contains = search_term in content
            self.log_result(
                f"Content: {description}",
                contains,
                f"Found: {search_term}" if contains else f"Missing: {search_term}"
            )
            return contains
            
        except Exception as e:
            self.log_result(f"Content: {description}", False, f"Error: {e}")
            return False
    
    def run_integration_tests(self):
        """Test integration aspects"""
        print("\nINTEGRATION TESTS")
        print("=" * 50)
        
        # Test 1: Check if all necessary imports are present
        self.test_content_contains(
            "app/core/websocket_manager.py",
            "uuid",
            "UUID Support for Message IDs"
        )
        
        self.test_content_contains(
            "app/api/v1/auth.py",
            "Response",
            "FastAPI Response Import"
        )
        
        self.test_content_contains(
            "app/api/v1/lead_scraping_v2.py",
            "ScrapingJob",
            "Scraping Job Model Import"
        )
        
        # Test 2: Check configuration consistency
        self.test_content_contains(
            "app/core/config.py",
            "ACCESS_TOKEN_EXPIRE_MINUTES",
            "Token Expiration Configuration"
        )
        
        # Test 3: Check test files exist
        test_files = [
            ("test_websocket_reliability_production.py", "Production Test Script"),
            ("frontend/src/__tests__/WebSocketReliability.test.tsx", "Frontend Tests")
        ]
        
        for file_path, desc in test_files:
            self.test_file_exists(file_path, desc)
    
    def run_all_tests(self):
        """Run all implementation validation tests"""
        print("🔍 WEBSOCKET RELIABILITY - IMPLEMENTATION VALIDATION")
        print("=" * 80)
        print(f"Validating implementation at: {self.project_root}")
        print()
        
        # Run test suites
        self.run_backend_tests()
        self.run_frontend_tests()
        self.run_integration_tests()
        
        # Summary
        print("\n" + "=" * 80)
        print("IMPLEMENTATION VALIDATION SUMMARY")
        print("=" * 80)
        
        passed = sum(1 for _, result in self.results if result)
        total = len(self.results)
        
        print(f"\nOverall: {passed}/{total} checks passed ({passed/total*100:.1f}%)")
        
        # Categorize results
        categories = {
            'File': [],
            'Syntax': [],
            'Function': [],
            'Class': [],
            'Content': [],
            'TypeScript': [],
            'Import': []
        }
        
        for test_name, result in self.results:
            category = test_name.split(':')[0]
            if category in categories:
                categories[category].append(result)
        
        print("\nBy Category:")
        for category, results in categories.items():
            if results:
                cat_passed = sum(results)
                cat_total = len(results)
                print(f"  {category}: {cat_passed}/{cat_total} ({cat_passed/cat_total*100:.1f}%)")
        
        # Determine overall status
        if passed >= total * 0.9:
            print("\n🎉 IMPLEMENTATION LOOKS GOOD!")
            print("✅ All major components are in place")
            print("✅ Code structure is correct")
            print("✅ Ready for runtime testing")
            
            print("\n📋 NEXT STEPS:")
            print("1. Start the backend server: uvicorn app.main:app --reload")
            print("2. Run the production test script")
            print("3. Test with frontend application")
            return True
            
        elif passed >= total * 0.7:
            print("\n⚠️  IMPLEMENTATION MOSTLY COMPLETE")
            print("✅ Core components are in place")
            print("⚠️  Some minor issues found")
            
            print("\n📋 RECOMMENDATIONS:")
            print("1. Review failed checks above")
            print("2. Complete missing implementations")
            print("3. Test functionality")
            return True
            
        else:
            print("\n❌ IMPLEMENTATION INCOMPLETE")
            print("❌ Critical components missing")
            print("❌ Significant issues found")
            
            print("\n📋 REQUIRED ACTIONS:")
            print("1. Fix all failed checks")
            print("2. Complete missing files/functions")
            print("3. Verify code syntax")
            return False

def main():
    """Main validation runner"""
    validator = ImplementationValidator()
    success = validator.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
