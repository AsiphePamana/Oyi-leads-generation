#!/usr/bin/env python3
"""
Local Backend Runner for Testing Session Expiration Fixes
Runs the FastAPI backend locally without Docker for testing purposes
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

# Set environment variables
os.environ.setdefault("DATABASE_URL", "postgresql://postgres:changeme@localhost:5432/oyi_leads")
os.environ.setdefault("REDIS_URL", "redis://:changeme@localhost:6379/0")
os.environ.setdefault("SECRET_KEY", "your-super-secret-jwt-key-for-testing")
os.environ.setdefault("ENVIRONMENT", "development")

def main():
    """Run the FastAPI application locally"""
    
    print("🚀 Starting Oyi Backend Locally for Session Fixes Testing")
    print("=" * 60)
    
    # Check if required services are running
    try:
        import psycopg2
        import redis
        
        # Test PostgreSQL connection
        try:
            conn = psycopg2.connect(
                host="localhost",
                port=5432,
                database="oyi_leads",
                user="postgres",
                password="changeme"
            )
            conn.close()
            print("✅ PostgreSQL connection: OK")
        except Exception as e:
            print(f"❌ PostgreSQL connection failed: {e}")
            print("   Make sure PostgreSQL is running on localhost:5432")
            return False
        
        # Test Redis connection
        try:
            r = redis.Redis(host='localhost', port=6379, password='changeme', decode_responses=True)
            r.ping()
            print("✅ Redis connection: OK")
        except Exception as e:
            print(f"❌ Redis connection failed: {e}")
            print("   Make sure Redis is running on localhost:6379")
            return False
            
    except ImportError as e:
        print(f"❌ Missing required packages: {e}")
        print("   Run: pip install psycopg2-binary redis")
        return False
    
    print("\n🔧 Session Expiration Fixes Active:")
    print("   ✅ Token refresh on every API call")
    print("   ✅ WebSocket authentication")
    print("   ✅ Session keepalive support")
    print("   ✅ Session recovery mechanism")
    
    print(f"\n🌐 Starting server on http://localhost:8000")
    print("   📖 API Documentation: http://localhost:8000/docs")
    print("   🔍 Health Check: http://localhost:8000/health")
    print("   🔌 WebSocket Test: ws://localhost:8000/api/v1/ws/{user_id}?token={jwt_token}")
    
    print("\n📊 Test the session fixes:")
    print("   1. Login to get a JWT token")
    print("   2. Make API calls to /api/v1/scraping/quota")
    print("   3. Check for X-New-Token header in responses")
    print("   4. Test WebSocket connection with token")
    
    print("\n" + "=" * 60)
    
    try:
        # Import and run the FastAPI app
        from app.main import app
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info",
            access_log=True
        )
        
    except ImportError as e:
        print(f"❌ Failed to import FastAPI app: {e}")
        print("   Make sure you're in the correct directory and all dependencies are installed")
        return False
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
