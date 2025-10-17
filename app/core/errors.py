"""
Standardized error messages and exceptions
Prevents information disclosure through error messages
"""

from fastapi import HTTPException, status


class StandardizedErrors:
    """Standardized error messages that don't reveal sensitive information"""
    
    # Generic errors (don't reveal if resource exists)
    RESOURCE_NOT_FOUND = "Resource not found"
    ACCESS_DENIED = "Access denied"
    INVALID_REQUEST = "Invalid request"
    OPERATION_FAILED = "Operation failed"
    
    # Authentication errors
    INVALID_CREDENTIALS = "Invalid credentials"
    TOKEN_EXPIRED = "Authentication token expired"
    UNAUTHORIZED = "Authentication required"
    
    # Authorization errors
    INSUFFICIENT_PERMISSIONS = "Insufficient permissions"
    FORBIDDEN = "This action is forbidden"
    
    # Validation errors
    INVALID_INPUT = "Invalid input provided"
    MISSING_REQUIRED_FIELD = "Required field missing"
    INVALID_FORMAT = "Invalid format"
    
    # Rate limiting
    RATE_LIMIT_EXCEEDED = "Too many requests. Please try again later"
    
    # Quota errors
    QUOTA_EXCEEDED = "Quota limit exceeded"
    FEATURE_NOT_AVAILABLE = "This feature is not available in your current package"
    
    # Business logic errors
    DUPLICATE_ENTRY = "This entry already exists"
    LIMIT_REACHED = "Limit reached"
    INVALID_OPERATION = "This operation is not allowed"


def raise_not_found(detail: str = None):
    """Raise a standardized 404 error"""
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=detail or StandardizedErrors.RESOURCE_NOT_FOUND
    )


def raise_forbidden(detail: str = None):
    """Raise a standardized 403 error"""
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=detail or StandardizedErrors.ACCESS_DENIED
    )


def raise_unauthorized(detail: str = None):
    """Raise a standardized 401 error"""
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail or StandardizedErrors.UNAUTHORIZED,
        headers={"WWW-Authenticate": "Bearer"}
    )


def raise_bad_request(detail: str = None):
    """Raise a standardized 400 error"""
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=detail or StandardizedErrors.INVALID_REQUEST
    )


def raise_rate_limit():
    """Raise a rate limit error"""
    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail=StandardizedErrors.RATE_LIMIT_EXCEEDED
    )


def raise_quota_exceeded(quota_type: str = None):
    """Raise a quota exceeded error"""
    detail = StandardizedErrors.QUOTA_EXCEEDED
    if quota_type:
        detail = f"{quota_type.capitalize()} quota exceeded"
    
    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail=detail
    )


def raise_feature_unavailable():
    """Raise a feature not available error"""
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=StandardizedErrors.FEATURE_NOT_AVAILABLE
    )
