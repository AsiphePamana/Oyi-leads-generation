from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from app.core.config import settings

app = FastAPI(
    title="Oyi Lead Generator API",
    description="AI-powered lead generation and email campaign management system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware - Use ALLOWED_ORIGINS from environment variable
# This allows the app to work in both development and production
allowed_origins = settings.ALLOWED_ORIGINS.split(",") if settings.ALLOWED_ORIGINS else [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://localhost:3001",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3001",
    # Local network IPs for mobile/tablet testing
    "http://192.168.0.145:3000",
    "http://192.168.0.145:3001",
    "http://192.168.0.145:5173",
]

print(f"🔧 [CORS] Allowed origins configured: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,  # Use the list of allowed origins
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|192\.168\.0\.\d+):(3000|3001|5173)",  # Regex as backup
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, PUT, DELETE, OPTIONS, etc.)
    allow_headers=["*"],  # Allow all headers (Content-Type, Authorization, etc.)
    expose_headers=["*"],  # Expose all headers to the frontend
)

@app.get("/")
async def root():
    return {"message": "Oyi Lead Generator API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "oyi-backend"}

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """Return empty response for favicon requests to avoid 404 errors"""
    return Response(status_code=204)

# Include API routes
from app.api.v1.api import api_router
app.include_router(api_router, prefix="/api/v1")
