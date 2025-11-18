from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Oyi Lead Generator API",
    description="AI-powered lead generation and email campaign management system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Startup event to seed packages and setup super admin
@app.on_event("startup")
async def startup_event():
    """Run startup tasks"""
    try:
        logger.info("Running startup tasks...")
        
        # Seed default packages if they don't exist
        from seed_default_packages import seed_packages
        count = seed_packages()
        
        if count > 0:
            logger.info(f"✅ Packages seeded: {count} packages available")
        else:
            logger.info("✅ Packages already exist")
        
        # Setup super admin user
        setup_super_admin()
            
    except Exception as e:
        logger.error(f"Error during startup: {e}")
        # Don't fail startup if seeding fails
        pass

def setup_super_admin():
    """Ensure super admin exists on startup"""
    try:
        from app.core.database import SessionLocal
        from app.models.user import User, UserRole
        from app.core.security import get_password_hash
        
        db = SessionLocal()
        
        SUPER_ADMIN_EMAIL = "asiphe.pamana@sics.co.za"
        SUPER_ADMIN_PASSWORD = "Oyintando@33"
        
        user = db.query(User).filter(User.email == SUPER_ADMIN_EMAIL).first()
        
        if not user:
            # Create super admin
            user = User(
                email=SUPER_ADMIN_EMAIL,
                password_hash=get_password_hash(SUPER_ADMIN_PASSWORD),
                first_name="Asiphe",
                last_name="Pamana",
                company_name="SICS Digital Agency",
                role=UserRole.SUPER_ADMIN,
                is_active=True,
                is_email_verified=True
            )
            db.add(user)
            db.commit()
            logger.info(f"✅ Super admin created: {SUPER_ADMIN_EMAIL}")
        elif user.role != UserRole.SUPER_ADMIN:
            # Update to super admin if not already
            user.role = UserRole.SUPER_ADMIN
            user.password_hash = get_password_hash(SUPER_ADMIN_PASSWORD)
            user.is_active = True
            user.is_email_verified = True
            db.commit()
            logger.info(f"✅ User promoted to super admin: {SUPER_ADMIN_EMAIL}")
        else:
            logger.info(f"✅ Super admin already exists: {SUPER_ADMIN_EMAIL}")
        
        db.close()
    except Exception as e:
        logger.error(f"Error setting up super admin: {e}")
        import traceback
        logger.error(traceback.format_exc())

# CORS middleware - Always include development origins plus any from environment
development_origins = [
    "http://localhost:3000",
    "http://localhost:5173", 
    "http://localhost:3001",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3001",
    # Current machine IP (updated)
    "http://192.168.0.185:3000",
    "http://192.168.0.185:3001", 
    "http://192.168.0.185:5173",
    # Previous machine IP
    "http://192.168.0.177:3000",
    "http://192.168.0.177:3001", 
    "http://192.168.0.177:5173",
    # Previous IP that frontend might be using
    "http://192.168.0.137:3000",
    "http://192.168.0.137:3001",
    "http://192.168.0.137:5173",
    # Other local network IPs
    "http://192.168.0.145:3000",
    "http://192.168.0.145:3001",
    "http://192.168.0.145:5173",
    "http://192.168.0.185:3000",
    "http://192.168.0.185:3001",
    "http://192.168.0.185:5173",
    "http://192.168.0.240:3000",
    "http://192.168.0.240:3001",
    "http://192.168.0.240:5173",
]

# Combine environment origins with development origins
env_origins = settings.ALLOWED_ORIGINS.split(",") if settings.ALLOWED_ORIGINS else []
allowed_origins = list(set(development_origins + env_origins))  # Remove duplicates

print(f" [CORS] Allowed origins configured: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,  # Use the list of allowed origins
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|192\.168\.0\.\d+):(3000|3001|5173)",  # Regex as backup
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH", "HEAD"],  # Explicit methods
    allow_headers=[
        "Accept",
        "Accept-Language", 
        "Content-Language",
        "Content-Type",
        "Authorization",
        "X-Requested-With",
        "X-CSRFToken",
        "Cache-Control",
        "Pragma"
    ],  # Explicit headers that are commonly used
    expose_headers=["*"],  # Expose all headers to the frontend
)

# Exception handlers that include CORS headers
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTP exceptions with CORS headers"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers={
            "Access-Control-Allow-Origin": request.headers.get("origin", "*"),
            "Access-Control-Allow-Credentials": "true",
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with CORS headers"""
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()},
        headers={
            "Access-Control-Allow-Origin": request.headers.get("origin", "*"),
            "Access-Control-Allow-Credentials": "true",
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle all other exceptions with CORS headers"""
    logger.error(f"Unhandled exception: {exc}")
    import traceback
    logger.error(traceback.format_exc())
    
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"},
        headers={
            "Access-Control-Allow-Origin": request.headers.get("origin", "*"),
            "Access-Control-Allow-Credentials": "true",
        }
    )

@app.get("/")
async def root():
    return {"message": "Oyi Lead Generator API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    from datetime import datetime
    return {
        "status": "healthy", 
        "service": "oyi-backend",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """Return empty response for favicon requests to avoid 404 errors"""
    return Response(status_code=204)

# Test CORS endpoint
@app.get("/api/v1/test-cors")
async def test_cors():
    """Test endpoint to verify CORS is working"""
    return {"message": "CORS is working!", "timestamp": "2025-11-13T22:40:00Z"}

# Include API routes
from app.api.v1.api import api_router
app.include_router(api_router, prefix="/api/v1")
