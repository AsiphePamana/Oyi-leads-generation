from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import asyncio
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.lead import Lead
from app.models.organization import Organization
from app.models.package import Package
from app.services.lead_generation_service import lead_generation_service

router = APIRouter()


class LeadGenerationRequest(BaseModel):
    """Request to generate leads"""
    platform: str  # linkedin, google_maps, facebook
    industry: Optional[str] = None
    location: str
    job_titles: Optional[List[str]] = None
    business_type: Optional[str] = None
    page_category: Optional[str] = None
    company_size: Optional[str] = None
    max_results: int = Field(
        default=50,
        gt=0,
        le=200,
        description="Number of leads to generate (maximum 200 per request for performance)"
    )
    save_immediately: bool = False


class ConnectionManager:
    """Manage WebSocket connections for real-time progress"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[f"user_{user_id}"] = websocket
    
    def disconnect(self, user_id: int):
        key = f"user_{user_id}"
        if key in self.active_connections:
            del self.active_connections[key]
    
    async def send_progress(self, user_id: int, message: dict):
        key = f"user_{user_id}"
        if key in self.active_connections:
            try:
                await self.active_connections[key].send_json(message)
            except:
                self.disconnect(user_id)


manager = ConnectionManager()


@router.get("/platforms")
async def get_available_platforms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of available scraping platforms based on user's package"""
    
    # Get user's organization and package
    if not current_user.user_organizations:
        return {"platforms": [], "message": "No organization found"}
    
    org = current_user.user_organizations[0].organization
    package = None
    
    if org.package_id:
        package = db.query(Package).filter(Package.id == org.package_id).first()
    
    # Define all platforms
    all_platforms = [
        {
            "id": "google_maps",
            "name": "Google Maps Scraping",
            "description": "Find local businesses on Google Maps",
            "available": package.allow_google_maps if package else False,
            "filters": ["business_type", "location"],
            "requires_upgrade": not (package and package.allow_google_maps)
        },
        {
            "id": "linkedin",
            "name": "LinkedIn Scraping",
            "description": "Find professionals and companies on LinkedIn",
            "available": package.allow_linkedin if package else False,
            "filters": ["industry", "location", "job_titles", "company_size"],
            "requires_upgrade": not (package and package.allow_linkedin)
        },
        {
            "id": "facebook",
            "name": "Facebook Scraping",
            "description": "Find Facebook pages and businesses",
            "available": package.allow_facebook if package else False,
            "filters": ["page_category", "location"],
            "requires_upgrade": not (package and package.allow_facebook),
            "beta": True  # Facebook scraping is in beta testing
        }
    ]
    
    return {
        "platforms": all_platforms,
        "current_package": {
            "id": package.id if package else None,
            "name": package.display_name if package else "No Package",
            "scraping_enabled": package is not None
        } if package else None
    }


@router.post("/validate-filters")
async def validate_filters(
    platform: str,
    filters: dict,
    current_user: User = Depends(get_current_user)
):
    """Validate filters before generating leads"""
    result = lead_generation_service.validate_filters(platform, filters)
    return result


@router.post("/generate")
async def generate_leads(
    request: LeadGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate leads from specified platform
    Returns immediately with job ID, use WebSocket for progress
    """
    
    # Check organization
    if not current_user.user_organizations:
        raise HTTPException(status_code=400, detail="No organization found")
    
    org = current_user.user_organizations[0].organization
    
    # Check package permissions
    if not org.package_id:
        raise HTTPException(
            status_code=403,
            detail="No subscription package assigned. Contact your administrator."
        )
    
    package = db.query(Package).filter(Package.id == org.package_id).first()
    if not package:
        raise HTTPException(
            status_code=403,
            detail="Invalid package. Contact support."
        )
    
    # Validate platform access based on package
    platform_permissions = {
        "google_maps": package.allow_google_maps,
        "linkedin": package.allow_linkedin,
        "facebook": package.allow_facebook
    }
    
    if request.platform not in platform_permissions:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown platform: {request.platform}"
        )
    
    if not platform_permissions[request.platform]:
        raise HTTPException(
            status_code=403,
            detail=f"Your current package ({package.display_name}) does not include access to {request.platform}. Please upgrade your plan."
        )
    
    # Check lead generation quota
    current_leads = db.query(Lead).filter(Lead.organization_id == org.id).count()
    quota_limit = org.lead_generation_limit or 10000
    
    if current_leads + request.max_results > quota_limit:
        raise HTTPException(
            status_code=429,
            detail=f"Quota exceeded. Current: {current_leads}, Limit: {quota_limit}"
        )
    
    # Build filters
    filters = {
        "industry": request.industry,
        "location": request.location,
        "job_titles": request.job_titles,
        "business_type": request.business_type,
        "page_category": request.page_category,
        "company_size": request.company_size
    }
    
    # Remove None values
    filters = {k: v for k, v in filters.items() if v is not None}
    
    # Validate filters
    validation = lead_generation_service.validate_filters(request.platform, filters)
    if not validation["valid"]:
        raise HTTPException(
            status_code=400,
            detail={"errors": validation["errors"]}
        )
    
    # Progress callback for WebSocket updates
    async def progress_callback(progress_data):
        await manager.send_progress(current_user.id, progress_data)
    
    # Generate leads (now async)
    result = await lead_generation_service.generate_leads(
        platform=request.platform,
        filters=filters,
        max_results=request.max_results,
        progress_callback=progress_callback
    )
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to generate leads")
        )
    
    # Save leads if requested
    saved_leads = []
    if request.save_immediately:
        for lead_data in result.get("leads", []):
            lead = Lead(
                organization_id=org.id,
                created_by_id=current_user.id,
                company=lead_data.get("company"),
                email=lead_data.get("email"),
                phone=lead_data.get("phone"),
                website=lead_data.get("website"),
                address=lead_data.get("address"),
                city=lead_data.get("city"),
                source=lead_data.get("source"),
                status="new",
                notes=f"Generated from {request.platform}"
            )
            db.add(lead)
            saved_leads.append(lead)
        
        db.commit()
        
        # Refresh to get IDs
        for lead in saved_leads:
            db.refresh(lead)
    
    return {
        "success": True,
        "platform": request.platform,
        "count": result.get("count", 0),
        "leads": result.get("leads", []),
        "saved": request.save_immediately,
        "saved_count": len(saved_leads) if request.save_immediately else 0,
        "saved_ids": [lead.id for lead in saved_leads] if request.save_immediately else []
    }


@router.post("/save-leads")
async def save_leads(
    leads: List[dict],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Save generated leads to database"""
    
    if not current_user.user_organizations:
        raise HTTPException(status_code=400, detail="No organization found")
    
    org = current_user.user_organizations[0].organization
    
    saved_leads = []
    for lead_data in leads:
        lead = Lead(
            organization_id=org.id,
            created_by_id=current_user.id,
            company=lead_data.get("company"),
            email=lead_data.get("email"),
            phone=lead_data.get("phone"),
            website=lead_data.get("website"),
            address=lead_data.get("address"),
            city=lead_data.get("city"),
            source=lead_data.get("source"),
            status="new",
            notes=lead_data.get("notes", "")
        )
        db.add(lead)
        saved_leads.append(lead)
    
    db.commit()
    
    return {
        "success": True,
        "saved_count": len(saved_leads),
        "message": f"Saved {len(saved_leads)} leads"
    }


@router.websocket("/ws/progress")
async def websocket_progress(
    websocket: WebSocket,
    token: str
):
    """WebSocket endpoint for real-time progress updates"""
    
    # TODO: Validate token and get user
    # For now, accept connection
    user_id = 1  # Replace with actual user ID from token
    
    await manager.connect(user_id, websocket)
    
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            
            # Echo back for ping/pong
            if data == "ping":
                await websocket.send_text("pong")
    
    except WebSocketDisconnect:
        manager.disconnect(user_id)


@router.get("/quota")
async def get_quota_info(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get lead generation quota information"""
    
    if not current_user.user_organizations:
        return {
            "quota_limit": 0,
            "quota_used": 0,
            "quota_remaining": 0,
            "percentage_used": 0
        }
    
    org = current_user.user_organizations[0].organization
    quota_limit = org.lead_generation_limit or 10000
    quota_used = db.query(Lead).filter(Lead.organization_id == org.id).count()
    quota_remaining = max(0, quota_limit - quota_used)
    percentage_used = (quota_used / quota_limit * 100) if quota_limit > 0 else 0
    
    return {
        "quota_limit": quota_limit,
        "quota_used": quota_used,
        "quota_remaining": quota_remaining,
        "percentage_used": round(percentage_used, 2)
    }
