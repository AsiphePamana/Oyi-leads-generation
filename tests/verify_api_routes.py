"""
Verify API Routes Registration
Check that all new routes are registered correctly
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

def verify_api_routes():
    """Verify all new API routes are registered"""
    print("🔍 Verifying API Routes Registration...")
    print()
    
    try:
        from app.api.v1 import api_router
        from fastapi import FastAPI
        
        # Create temp app to check routes
        app = FastAPI()
        app.include_router(api_router, prefix="/api/v1")
        
        # Get all routes
        routes = [route.path for route in app.routes if hasattr(route, 'path')]
        
        # Expected routes from Phases 5-6
        expected_routes = [
            # Phase 5: Token-based approve/decline
            '/api/v1/package-requests/{request_id}/approve/{token}',
            '/api/v1/package-requests/{request_id}/decline/{token}',
            
            # Phase 6: Notifications
            '/api/v1/notifications',
            '/api/v1/notifications/unread-count',
            '/api/v1/notifications/{notification_id}',
            '/api/v1/notifications/{notification_id}/read',
            '/api/v1/notifications/mark-all-read',
        ]
        
        print("📋 Checking API Routes:")
        all_registered = True
        
        for expected in expected_routes:
            # Check if route exists (exact match or parameterized match)
            exists = any(expected in route or route in expected for route in routes)
            status = "✅" if exists else "❌"
            print(f"  {status} {expected}")
            
            if not exists:
                all_registered = False
        
        print()
        print("=" * 60)
        
        if all_registered:
            print("✅ ALL API ROUTES REGISTERED SUCCESSFULLY!")
            print(f"Total routes in API: {len(routes)}")
            print("=" * 60)
            return True
        else:
            print("❌ SOME API ROUTES ARE MISSING!")
            print("=" * 60)
            return False
            
    except Exception as e:
        print(f"❌ Error verifying routes: {e}")
        return False


if __name__ == "__main__":
    success = verify_api_routes()
    sys.exit(0 if success else 1)
