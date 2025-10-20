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

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://192.168.0.183:3000",
        "http://192.168.0.183:3001",
    ],  # Explicitly allow frontend origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
