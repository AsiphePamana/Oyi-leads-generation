"""
Package Request Management API
Allows users to request package upgrades, Super Admin to approve/reject
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Request
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime, timezone
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.database import get_db
from app.core.permissions import get_current_user, require_super_admin
from app.core.errors import raise_bad_request, raise_not_found, raise_rate_limit
from app.models.user import User
from app.models.package import Package
from app.models.package_request import PackageRequest, RequestStatus
from app.models.organization import Organization
from app.models.associations import UserOrganization

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


class PackageRequestCreate(BaseModel):
    """Create package request"""
    package_id: int


class PackageRequestResponse(BaseModel):
    """Package request response"""
    id: int
    user_id: int
    package_id: int
    status: str
    requested_at: str
    reviewed_at: Optional[str] = None
    reviewed_by: Optional[int] = None


# ============================================
# USER ENDPOINTS
# ============================================

@router.get("/packages")
async def list_packages_for_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all active packages (for regular users)"""
    packages = db.query(Package).filter(Package.is_active == True).order_by(Package.price_monthly).all()
    
    return {
        "packages": [pkg.to_dict() for pkg in packages],
        "count": len(packages)
    }


@router.post("/package-requests", status_code=status.HTTP_201_CREATED)
async def create_package_request(
    request_data: PackageRequestCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit a package access request"""
    
    # Verify package exists and is active
    package = db.query(Package).filter(
        and_(
            Package.id == request_data.package_id,
            Package.is_active == True
        )
    ).first()
    
    if not package:
        raise HTTPException(
            status_code=404,
            detail="Package not found or not available"
        )
    
    # Check if user already has a pending or approved request for this package
    existing_request = db.query(PackageRequest).filter(
        and_(
            PackageRequest.user_id == current_user.id,
            PackageRequest.package_id == request_data.package_id,
            PackageRequest.status.in_([RequestStatus.PENDING, RequestStatus.APPROVED])
        )
    ).first()
    
    if existing_request:
        if existing_request.status == RequestStatus.PENDING:
            raise HTTPException(
                status_code=400,
                detail="You already have a pending request for this package"
            )
        elif existing_request.status == RequestStatus.APPROVED:
            raise HTTPException(
                status_code=400,
                detail="You already have access to this package"
            )
    
    # Create new request
    package_request = PackageRequest(
        user_id=current_user.id,
        package_id=request_data.package_id,
        status=RequestStatus.PENDING
    )
    
    db.add(package_request)
    db.commit()
    db.refresh(package_request)
    
    # Send notification email to super admins (background task)
    background_tasks.add_task(
        notify_super_admins_new_request,
        db,
        package_request.id,
        current_user.email,
        package.display_name
    )
    
    return {
        "success": True,
        "message": "Package request submitted successfully. Waiting for admin approval.",
        "request": package_request.to_dict()
    }


@router.get("/package-requests/my-requests")
async def get_my_package_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user's package requests"""
    requests = db.query(PackageRequest).filter(
        PackageRequest.user_id == current_user.id
    ).order_by(PackageRequest.requested_at.desc()).all()
    
    return {
        "requests": [req.to_dict() for req in requests],
        "count": len(requests)
    }


# ============================================
# SUPER ADMIN ENDPOINTS
# ============================================

@router.get("/super-admin/package-requests")
async def list_all_package_requests(
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """List all package requests (Super Admin only)"""
    query = db.query(PackageRequest)
    
    # Filter by status if provided
    if status_filter:
        try:
            status_enum = RequestStatus(status_filter)
            query = query.filter(PackageRequest.status == status_enum)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status: {status_filter}. Must be one of: pending, approved, rejected"
            )
    
    requests = query.order_by(PackageRequest.requested_at.desc()).all()
    
    return {
        "requests": [req.to_dict() for req in requests],
        "count": len(requests),
        "stats": {
            "total": len(requests),
            "pending": db.query(PackageRequest).filter(PackageRequest.status == RequestStatus.PENDING).count(),
            "approved": db.query(PackageRequest).filter(PackageRequest.status == RequestStatus.APPROVED).count(),
            "rejected": db.query(PackageRequest).filter(PackageRequest.status == RequestStatus.REJECTED).count()
        }
    }


@router.post("/super-admin/package-requests/{request_id}/approve")
async def approve_package_request(
    request_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Approve a package request (Super Admin only)"""
    
    # Get the request
    package_request = db.query(PackageRequest).filter(PackageRequest.id == request_id).first()
    
    if not package_request:
        raise HTTPException(status_code=404, detail="Package request not found")
    
    if package_request.status != RequestStatus.PENDING:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot approve request with status: {package_request.status}"
        )
    
    # Get the package
    package = db.query(Package).filter(Package.id == package_request.package_id).first()
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    # Get user's organization
    user = db.query(User).filter(User.id == package_request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get organization from user_organizations relationship
    if not user.user_organizations or len(user.user_organizations) == 0:
        raise HTTPException(
            status_code=400,
            detail="User does not belong to any organization. Cannot assign package."
        )
    
    # Get the first organization the user belongs to
    user_org = user.user_organizations[0]
    organization = user_org.organization
    
    if not organization:
        raise HTTPException(
            status_code=400,
            detail="Organization not found. Cannot assign package."
        )
    
    # Update request status
    package_request.status = RequestStatus.APPROVED
    package_request.reviewed_at = datetime.now(timezone.utc)
    package_request.reviewed_by = current_user.id
    
    # Assign package to organization
    old_package_id = organization.package_id
    organization.package_id = package.id
    
    # Update organization quotas from package
    organization.lead_generation_limit = package.lead_generation_limit
    organization.email_sending_limit = package.email_sending_limit
    
    # If it's a trial package, set trial dates
    if package.is_trial:
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        organization.trial_start_date = now
        organization.trial_end_date = now + timedelta(days=package.trial_duration_days)
        organization.is_trial_expired = False
    else:
        # Clear trial dates for non-trial packages
        organization.trial_start_date = None
        organization.trial_end_date = None
        organization.is_trial_expired = False
    
    db.commit()
    db.refresh(package_request)
    db.refresh(organization)
    
    # Send approval email to user (background task)
    background_tasks.add_task(
        send_approval_email,
        user.email,
        package.display_name
    )
    
    return {
        "success": True,
        "message": f"Package request approved. '{package.display_name}' assigned to user's organization.",
        "request": package_request.to_dict(),
        "organization": {
            "id": organization.id,
            "name": organization.name,
            "old_package_id": old_package_id,
            "new_package_id": package.id
        }
    }


@router.post("/super-admin/package-requests/{request_id}/reject")
async def reject_package_request(
    request_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_super_admin)
):
    """Reject a package request (Super Admin only)"""
    
    # Get the request
    package_request = db.query(PackageRequest).filter(PackageRequest.id == request_id).first()
    
    if not package_request:
        raise HTTPException(status_code=404, detail="Package request not found")
    
    if package_request.status != RequestStatus.PENDING:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot reject request with status: {package_request.status}"
        )
    
    # Get the package and user for email
    package = db.query(Package).filter(Package.id == package_request.package_id).first()
    user = db.query(User).filter(User.id == package_request.user_id).first()
    
    # Update request status
    package_request.status = RequestStatus.REJECTED
    package_request.reviewed_at = datetime.now(timezone.utc)
    package_request.reviewed_by = current_user.id
    
    db.commit()
    db.refresh(package_request)
    
    # Send rejection email to user (background task)
    if user and package:
        background_tasks.add_task(
            send_rejection_email,
            user.email,
            package.display_name
        )
    
    return {
        "success": True,
        "message": "Package request rejected",
        "request": package_request.to_dict()
    }


# ============================================
# EMAIL NOTIFICATION FUNCTIONS
# ============================================

async def notify_super_admins_new_request(db: Session, request_id: int, user_email: str, package_name: str):
    """Notify super admins of new package request"""
    try:
        # Get all super admins
        super_admins = db.query(User).filter(User.role == "super_admin").all()
        
        for admin in super_admins:
            if admin.email:
                subject = f"New Package Request: {package_name}"
                body = f"""
                <h2>New Package Access Request</h2>
                <p>A user has requested access to a package:</p>
                <ul>
                    <li><strong>User:</strong> {user_email}</li>
                    <li><strong>Package:</strong> {package_name}</li>
                    <li><strong>Request ID:</strong> {request_id}</li>
                </ul>
                <p>Please review and approve/reject this request in the admin dashboard.</p>
                <p><a href="http://localhost:3000/super-admin/package-requests">View Package Requests</a></p>
                """
                
                await send_email(
                    to_email=admin.email,
                    subject=subject,
                    body=body
                )
    except Exception as e:
        print(f"Error sending notification to super admins: {e}")


async def send_approval_email(user_email: str, package_name: str):
    """Send approval email to user"""
    try:
        subject = f"Package Request Approved: {package_name}"
        body = f"""
        <h2>Your Package Request Has Been Approved!</h2>
        <p>Great news! Your request for the <strong>{package_name}</strong> package has been approved.</p>
        <p>You now have access to all the features included in this package.</p>
        <p><a href="http://localhost:3000/dashboard">Go to Dashboard</a></p>
        <p>If you have any questions, please contact our support team.</p>
        """
        
        await send_email(
            to_email=user_email,
            subject=subject,
            body=body
        )
    except Exception as e:
        print(f"Error sending approval email: {e}")


async def send_rejection_email(user_email: str, package_name: str):
    """Send rejection email to user"""
    try:
        subject = f"Package Request Update: {package_name}"
        body = f"""
        <h2>Package Request Status Update</h2>
        <p>Thank you for your interest in the <strong>{package_name}</strong> package.</p>
        <p>Unfortunately, we are unable to approve your request at this time.</p>
        <p>If you have any questions or would like to discuss alternative options, please contact our support team.</p>
        <p><a href="mailto:support@oyileadgen.com">Contact Support</a></p>
        """
        
        await send_email(
            to_email=user_email,
            subject=subject,
            body=body
        )
    except Exception as e:
        print(f"Error sending rejection email: {e}")
