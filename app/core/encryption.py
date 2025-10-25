"""
Email Password Encryption Utilities
Encrypt/decrypt SMTP passwords for secure storage
"""

import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import logging

logger = logging.getLogger(__name__)


class PasswordEncryption:
    """Handles encryption and decryption of SMTP passwords"""
    
    _fernet = None
    
    @classmethod
    def _get_encryption_key(cls) -> bytes:
        """
        Get or generate encryption key from environment
        
        Returns:
            Encryption key bytes
        """
        # Get encryption key from environment or generate one
        encryption_secret = os.getenv("ENCRYPTION_SECRET_KEY", "default-secret-key-change-in-production")
        
        # Derive a proper encryption key from the secret
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'oyi-leads-salt',  # Static salt for consistency
            iterations=100000,
            backend=default_backend()
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(encryption_secret.encode()))
        return key
    
    @classmethod
    def _get_fernet(cls) -> Fernet:
        """Get or create Fernet cipher instance"""
        if cls._fernet is None:
            key = cls._get_encryption_key()
            cls._fernet = Fernet(key)
        return cls._fernet
    
    @classmethod
    def encrypt_password(cls, plain_password: str) -> str:
        """
        Encrypt a plain text password
        
        Args:
            plain_password: Plain text password
            
        Returns:
            Encrypted password as string
        """
        if not plain_password:
            return ""
        
        try:
            fernet = cls._get_fernet()
            encrypted_bytes = fernet.encrypt(plain_password.encode())
            return encrypted_bytes.decode()
        except Exception as e:
            logger.error(f"❌ Password encryption failed: {e}")
            # In case of encryption failure, return empty to prevent storing plain text
            return ""
    
    @classmethod
    def decrypt_password(cls, encrypted_password: str) -> str:
        """
        Decrypt an encrypted password
        
        Args:
            encrypted_password: Encrypted password string
            
        Returns:
            Plain text password
        """
        if not encrypted_password:
            return ""
        
        try:
            fernet = cls._get_fernet()
            decrypted_bytes = fernet.decrypt(encrypted_password.encode())
            return decrypted_bytes.decode()
        except Exception as e:
            logger.error(f"❌ Password decryption failed: {e}")
            # If decryption fails, might be a plain text password (migration case)
            # Return empty to be safe
            return ""
    
    @classmethod
    def is_encrypted(cls, password: str) -> bool:
        """
        Check if a password appears to be encrypted
        
        Args:
            password: Password string to check
            
        Returns:
            True if appears encrypted, False otherwise
        """
        if not password:
            return False
        
        # Encrypted passwords start with 'gAAAAA' (Fernet token prefix)
        return password.startswith('gAAAAA')


# Convenience functions
def encrypt_password(plain_password: str) -> str:
    """Encrypt a password"""
    return PasswordEncryption.encrypt_password(plain_password)


def decrypt_password(encrypted_password: str) -> str:
    """Decrypt a password"""
    return PasswordEncryption.decrypt_password(encrypted_password)


def is_encrypted(password: str) -> bool:
    """Check if password is encrypted"""
    return PasswordEncryption.is_encrypted(password)
