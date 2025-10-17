#!/usr/bin/env python3
"""
Simple Health Check (No External Dependencies)
Tests if all services are working
"""

import sys
import time
import subprocess

def check_redis():
    """Check if Redis is running"""
    try:
        result = subprocess.run(['redis-cli', 'ping'], capture_output=True, text=True, timeout=2)
        if result.returncode == 0 and 'PONG' in result.stdout:
            return True, "Redis is running"
        return False, "Redis not responding"
    except Exception as e:
        return False, f"Redis error: {str(e)}"

def check_port(port, service_name):
    """Check if a port is listening"""
    try:
        result = subprocess.run(['lsof', '-i', f':{port}', '-sTCP:LISTEN'], 
                              capture_output=True, text=True, timeout=2)
        if result.returncode == 0 and result.stdout.strip():
            return True, f"{service_name} is running on port {port}"
        return False, f"{service_name} not running on port {port}"
    except Exception as e:
        return False, f"{service_name} error: {str(e)}"

def check_celery():
    """Check if Celery worker is running"""
    try:
        result = subprocess.run(['pgrep', '-f', 'celery.*worker'], 
                              capture_output=True, text=True, timeout=2)
        if result.returncode == 0 and result.stdout.strip():
            return True, "Celery worker is running"
        return False, "Celery worker not running"
    except Exception as e:
        return False, f"Celery error: {str(e)}"

def main():
    print("\n" + "="*60)
    print("  OYI LEAD GENERATION - HEALTH CHECK".center(60))
    print("="*60 + "\n")
    
    print("Testing services...\n")
    
    tests = [
        ("Redis", check_redis),
        ("FastAPI (port 8000)", lambda: check_port(8000, "FastAPI")),
        ("Frontend (port 5173)", lambda: check_port(5173, "Frontend")),
        ("Celery Worker", check_celery),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success, message = test_func()
            status = "✅" if success else "❌"
            print(f"{status} {test_name}")
            print(f"   {message}")
            results.append(success)
        except Exception as e:
            print(f"❌ {test_name}")
            print(f"   Error: {str(e)}")
            results.append(False)
    
    # Summary
    print("\n" + "="*60)
    print("  SUMMARY".center(60))
    print("="*60 + "\n")
    
    passed = sum(results)
    total = len(results)
    percentage = (passed / total) * 100
    
    print(f"Tests Passed: {passed}/{total}")
    print(f"Success Rate: {percentage:.1f}%\n")
    
    if passed == total:
        print("🎉 ALL SYSTEMS OPERATIONAL!\n")
        print("URLs:")
        print("  • Frontend: http://localhost:5173")
        print("  • Backend:  http://localhost:8000")
        print("  • API Docs: http://localhost:8000/docs\n")
        return 0
    else:
        print("⚠️  SOME SERVICES NOT RUNNING\n")
        print("To start missing services:")
        if not results[0]:  # Redis
            print("  redis-server")
        if not results[1]:  # FastAPI
            print("  uvicorn app.main:app --reload")
        if not results[2]:  # Frontend
            print("  cd frontend && npm run dev")
        if not results[3]:  # Celery
            print("  celery -A app.core.celery_app worker --loglevel=info")
        print()
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nHealth check interrupted")
        sys.exit(1)
