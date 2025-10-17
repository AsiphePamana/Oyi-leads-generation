#!/usr/bin/env python3
"""
Health Check Script
Tests if all services and implementations are working
"""

import requests
import sys
import time
from colorama import init, Fore, Style

# Initialize colorama
init(autoreset=True)

def print_header(text):
    print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{text.center(60)}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")

def print_test(name, status, message=""):
    if status:
        print(f"{Fore.GREEN}✅ {name}{Style.RESET_ALL}")
        if message:
            print(f"   {Fore.WHITE}{message}{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}❌ {name}{Style.RESET_ALL}")
        if message:
            print(f"   {Fore.YELLOW}{message}{Style.RESET_ALL}")

def check_redis():
    """Check if Redis is running"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        return True, "Redis is running on port 6379"
    except Exception as e:
        return False, f"Redis error: {str(e)}"

def check_fastapi():
    """Check if FastAPI is running"""
    try:
        response = requests.get("http://localhost:8000/docs", timeout=5)
        if response.status_code == 200:
            return True, "FastAPI is running on port 8000"
        return False, f"FastAPI returned status {response.status_code}"
    except Exception as e:
        return False, f"FastAPI error: {str(e)}"

def check_frontend():
    """Check if React frontend is running"""
    try:
        response = requests.get("http://localhost:5173", timeout=5)
        if response.status_code == 200:
            return True, "Frontend is running on port 5173"
        return False, f"Frontend returned status {response.status_code}"
    except Exception as e:
        return False, f"Frontend error: {str(e)}"

def check_database():
    """Check database connection"""
    try:
        from app.core.database import engine
        connection = engine.connect()
        connection.close()
        return True, "Database connection successful"
    except Exception as e:
        return False, f"Database error: {str(e)}"

def check_api_endpoints():
    """Check if key API endpoints exist"""
    base_url = "http://localhost:8000"
    
    endpoints = [
        "/api/v1/auth/login",
        "/api/v1/scraping/google-places",
        "/api/v1/scraping/linkedin-profiles",
        "/api/v1/scraping/facebook-pages",
        "/api/v1/ai/generate-email",
        "/api/v1/settings/profile",
    ]
    
    results = []
    for endpoint in endpoints:
        try:
            # OPTIONS request to check if endpoint exists
            response = requests.options(f"{base_url}{endpoint}", timeout=3)
            results.append((endpoint, True))
        except:
            results.append((endpoint, False))
    
    success = all(r[1] for r in results)
    failed = [r[0] for r in results if not r[1]]
    
    if success:
        return True, f"All {len(endpoints)} endpoints available"
    else:
        return False, f"Missing endpoints: {', '.join(failed)}"

def check_env_variables():
    """Check if required environment variables are set"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    required = {
        "DATABASE_URL": os.getenv("DATABASE_URL"),
        "REDIS_URL": os.getenv("REDIS_URL"),
        "SECRET_KEY": os.getenv("SECRET_KEY"),
    }
    
    optional = {
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "APIFY_API_KEY": os.getenv("APIFY_API_KEY"),
        "HUNTER_IO_API_KEY": os.getenv("HUNTER_IO_API_KEY"),
        "GOOGLE_MAPS_API_KEY": os.getenv("GOOGLE_MAPS_API_KEY"),
    }
    
    missing_required = [k for k, v in required.items() if not v]
    missing_optional = [k for k, v in optional.items() if not v]
    
    if missing_required:
        return False, f"Missing required: {', '.join(missing_required)}"
    
    message = "All required variables set"
    if missing_optional:
        message += f" (Optional missing: {', '.join(missing_optional)})"
    
    return True, message

def main():
    print_header("🧪 OYI LEAD GENERATION - HEALTH CHECK")
    
    print(f"{Fore.YELLOW}Testing all services and implementations...{Style.RESET_ALL}\n")
    
    tests = [
        ("Environment Variables", check_env_variables),
        ("Redis Server", check_redis),
        ("PostgreSQL Database", check_database),
        ("FastAPI Backend", check_fastapi),
        ("React Frontend", check_frontend),
        ("API Endpoints", check_api_endpoints),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success, message = test_func()
            print_test(test_name, success, message)
            results.append(success)
        except Exception as e:
            print_test(test_name, False, f"Error: {str(e)}")
            results.append(False)
        time.sleep(0.5)
    
    # Summary
    print_header("📊 SUMMARY")
    
    passed = sum(results)
    total = len(results)
    percentage = (passed / total) * 100
    
    print(f"Tests Passed: {Fore.GREEN}{passed}/{total}{Style.RESET_ALL}")
    print(f"Success Rate: {Fore.GREEN}{percentage:.1f}%{Style.RESET_ALL}\n")
    
    if passed == total:
        print(f"{Fore.GREEN}🎉 ALL SYSTEMS OPERATIONAL!{Style.RESET_ALL}\n")
        print(f"{Fore.WHITE}You can now test the application:{Style.RESET_ALL}")
        print(f"  • Frontend: {Fore.CYAN}http://localhost:5173{Style.RESET_ALL}")
        print(f"  • Backend:  {Fore.CYAN}http://localhost:8000{Style.RESET_ALL}")
        print(f"  • API Docs: {Fore.CYAN}http://localhost:8000/docs{Style.RESET_ALL}\n")
        return 0
    else:
        print(f"{Fore.RED}⚠️  SOME TESTS FAILED{Style.RESET_ALL}\n")
        print(f"{Fore.YELLOW}Please check the errors above and:{Style.RESET_ALL}")
        print(f"  1. Ensure all services are running")
        print(f"  2. Check .env configuration")
        print(f"  3. Verify database connection")
        print(f"  4. Review logs for errors\n")
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}Health check interrupted{Style.RESET_ALL}")
        sys.exit(1)
