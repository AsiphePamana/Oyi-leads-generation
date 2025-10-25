#!/usr/bin/env python3
"""
Encrypt Existing SMTP Passwords
Migrate plain text SMTP passwords to encrypted format
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import SessionLocal
from app.models.user import User
from app.core.encryption import encrypt_password, is_encrypted
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    print("=" * 70)
    print("  ENCRYPT EXISTING SMTP PASSWORDS")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        # Get all users with SMTP passwords
        users_with_smtp = db.query(User).filter(
            User.smtp_password.isnot(None),
            User.smtp_password != ""
        ).all()
        
        if not users_with_smtp:
            print("\n✅ No users with SMTP passwords found")
            return
        
        print(f"\n📊 Found {len(users_with_smtp)} users with SMTP passwords\n")
        
        encrypted_count = 0
        already_encrypted_count = 0
        failed_count = 0
        
        for user in users_with_smtp:
            # Check if already encrypted
            if is_encrypted(user.smtp_password):
                print(f"  ⏭️  {user.email}: Already encrypted")
                already_encrypted_count += 1
                continue
            
            try:
                # Encrypt the password
                plain_password = user.smtp_password
                encrypted_password = encrypt_password(plain_password)
                
                if encrypted_password:
                    user.smtp_password = encrypted_password
                    print(f"  ✅ {user.email}: Encrypted successfully")
                    encrypted_count += 1
                else:
                    print(f"  ❌ {user.email}: Encryption failed")
                    failed_count += 1
            
            except Exception as e:
                print(f"  ❌ {user.email}: Error - {e}")
                failed_count += 1
        
        # Commit all changes
        if encrypted_count > 0:
            print(f"\n💾 Committing changes...")
            db.commit()
            print(f"✅ Successfully committed {encrypted_count} encrypted passwords")
        
        # Summary
        print("\n" + "=" * 70)
        print("  MIGRATION SUMMARY")
        print("=" * 70)
        print(f"\n📊 Results:")
        print(f"  ✅ Newly Encrypted: {encrypted_count}")
        print(f"  ⏭️  Already Encrypted: {already_encrypted_count}")
        print(f"  ❌ Failed: {failed_count}")
        print(f"  📝 Total Processed: {len(users_with_smtp)}")
        
        if encrypted_count > 0:
            print(f"\n🎉 Migration completed successfully!")
            print(f"   {encrypted_count} passwords are now encrypted")
        
        if failed_count > 0:
            print(f"\n⚠️  Warning: {failed_count} passwords failed to encrypt")
            print(f"   Check the error messages above")
        
        print("\n" + "=" * 70)
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    
    finally:
        db.close()


if __name__ == "__main__":
    main()
