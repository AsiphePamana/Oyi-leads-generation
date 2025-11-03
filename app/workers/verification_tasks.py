"""
Celery tasks for verification token management
"""
from celery import shared_task
from datetime import datetime, timezone, timedelta
from sqlalchemy import and_
import logging

from app.core.celery_app import celery_app
from app.core.database import get_db
from app.models.verification import VerificationToken

logger = logging.getLogger(__name__)


@celery_app.task
def cleanup_expired_tokens():
    """
    Clean up expired verification tokens older than 7 days
    This prevents the database from filling with old tokens
    and reduces false positives in token lookup
    """
    db = next(get_db())
    
    try:
        # Delete tokens that expired more than 7 days ago
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=7)
        
        deleted = db.query(VerificationToken).filter(
            VerificationToken.expires_at < cutoff_date
        ).delete(synchronize_session=False)
        
        db.commit()
        
        logger.info(f"Cleaned up {deleted} expired verification tokens")
        
        return {
            "success": True,
            "tokens_deleted": deleted,
            "cutoff_date": cutoff_date.isoformat()
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error cleaning up expired tokens: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        db.close()


@celery_app.task
def cleanup_old_used_tokens():
    """
    Clean up used verification tokens older than 30 days
    Keep them for a while for audit purposes, then remove
    """
    db = next(get_db())
    
    try:
        # Delete used tokens older than 30 days
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=30)
        
        deleted = db.query(VerificationToken).filter(
            and_(
                VerificationToken.is_used == True,
                VerificationToken.used_at < cutoff_date
            )
        ).delete(synchronize_session=False)
        
        db.commit()
        
        logger.info(f"Cleaned up {deleted} old used verification tokens")
        
        return {
            "success": True,
            "tokens_deleted": deleted,
            "cutoff_date": cutoff_date.isoformat()
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error cleaning up old used tokens: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        db.close()


@celery_app.task
def log_token_statistics():
    """
    Log statistics about verification tokens for monitoring
    """
    db = next(get_db())
    
    try:
        total_tokens = db.query(VerificationToken).count()
        unused_tokens = db.query(VerificationToken).filter(
            VerificationToken.is_used == False
        ).count()
        expired_tokens = db.query(VerificationToken).filter(
            VerificationToken.expires_at < datetime.now(timezone.utc)
        ).count()
        
        logger.info(
            f"Token Statistics: Total={total_tokens}, "
            f"Unused={unused_tokens}, Expired={expired_tokens}"
        )
        
        return {
            "total": total_tokens,
            "unused": unused_tokens,
            "expired": expired_tokens
        }
        
    finally:
        db.close()
