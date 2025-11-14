#!/usr/bin/env python3
"""
Debug Frontend Request Issues
Capture and analyze the exact requests being made
"""
import asyncio
import json
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create a debug app
debug_app = FastAPI(title="Debug Login Endpoint")

# Add CORS
debug_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@debug_app.middleware("http")
async def debug_middleware(request: Request, call_next):
    """Log all incoming requests"""
    
    # Capture request details
    body = await request.body()
    
    logger.info("=" * 60)
    logger.info("🔍 INCOMING REQUEST")
    logger.info("=" * 60)
    logger.info(f"Method: {request.method}")
    logger.info(f"URL: {request.url}")
    logger.info(f"Path: {request.url.path}")
    logger.info(f"Query: {request.url.query}")
    logger.info(f"Headers:")
    for name, value in request.headers.items():
        logger.info(f"  {name}: {value}")
    
    if body:
        try:
            body_json = json.loads(body.decode())
            logger.info(f"Body (JSON): {body_json}")
        except:
            logger.info(f"Body (raw): {body}")
    else:
        logger.info("Body: (empty)")
    
    logger.info("=" * 60)
    
    # Continue with the request
    response = await call_next(request)
    
    # Log response
    logger.info("📤 RESPONSE")
    logger.info(f"Status: {response.status_code}")
    logger.info(f"Headers:")
    for name, value in response.headers.items():
        logger.info(f"  {name}: {value}")
    logger.info("=" * 60)
    
    return response

@debug_app.post("/api/v1/auth/login")
async def debug_login(request: Request):
    """Debug version of login endpoint"""
    
    try:
        # Get request body
        body = await request.body()
        data = json.loads(body.decode())
        
        email = data.get('email')
        password = data.get('password')
        
        logger.info(f"🔐 LOGIN ATTEMPT:")
        logger.info(f"  Email: {email}")
        logger.info(f"  Password: {'*' * len(password) if password else 'None'}")
        
        # Test database connection
        from app.core.database import get_db
        from app.models.user import User
        from app.core.security import verify_password
        
        db = next(get_db())
        
        try:
            # Look for user
            user = db.query(User).filter(User.email == email).first()
            
            if not user:
                logger.error(f"❌ User not found: {email}")
                return JSONResponse(
                    status_code=401,
                    content={"detail": "User not found in database"}
                )
            
            logger.info(f"✅ User found: {user.email} (ID: {user.id})")
            
            # Check password
            if not verify_password(password, user.password_hash):
                logger.error(f"❌ Password incorrect for: {email}")
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Password verification failed"}
                )
            
            logger.info(f"✅ Password correct for: {email}")
            
            # Check active status
            if not user.is_active:
                logger.error(f"❌ User inactive: {email}")
                return JSONResponse(
                    status_code=400,
                    content={"detail": "User account is inactive"}
                )
            
            logger.info(f"✅ User is active: {email}")
            
            # Check email verification
            if not user.is_email_verified:
                logger.error(f"❌ Email not verified: {email}")
                return JSONResponse(
                    status_code=403,
                    content={"detail": "Please verify your email before logging in"}
                )
            
            logger.info(f"✅ Email verified: {email}")
            
            # Generate token
            from app.core.security import create_access_token
            token = create_access_token(data={"sub": email})
            
            logger.info(f"✅ Login successful for: {email}")
            
            return JSONResponse(
                status_code=200,
                content={
                    "access_token": token,
                    "token_type": "bearer",
                    "debug": "Login successful via debug endpoint"
                }
            )
            
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"❌ Login error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        
        return JSONResponse(
            status_code=500,
            content={"detail": f"Internal error: {str(e)}"}
        )

@debug_app.get("/api/v1/debug/users")
async def debug_users():
    """List all users for debugging"""
    
    try:
        from app.core.database import get_db
        from app.models.user import User
        
        db = next(get_db())
        
        try:
            users = db.query(User).all()
            
            user_list = []
            for user in users:
                user_list.append({
                    "id": user.id,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "is_active": user.is_active,
                    "is_email_verified": user.is_email_verified,
                    "role": str(user.role)
                })
            
            return {"users": user_list, "count": len(user_list)}
            
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"Error listing users: {e}")
        return JSONResponse(
            status_code=500,
            content={"detail": str(e)}
        )

if __name__ == "__main__":
    print("🚀 Starting Debug Server on port 8001")
    print("📍 Debug login endpoint: http://192.168.0.177:8001/api/v1/auth/login")
    print("📍 Debug users endpoint: http://192.168.0.177:8001/api/v1/debug/users")
    print("🔍 Check console for detailed request/response logs")
    print()
    print("To test:")
    print("1. Change frontend API_URL to http://192.168.0.177:8001")
    print("2. Try login from frontend")
    print("3. Check console logs for exact request details")
    
    uvicorn.run(debug_app, host="0.0.0.0", port=8001, log_level="info")
