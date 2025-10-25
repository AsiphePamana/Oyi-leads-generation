#!/usr/bin/env python3
"""
Update .env File with Email Configuration
Safely adds/updates email settings in .env file
"""

import os
import secrets
from pathlib import Path

# Configuration values
CONFIG = {
    # System SMTP
    "SYSTEM_SMTP_HOST": "mail.sics.co.za",
    "SYSTEM_SMTP_PORT": "587",
    "SYSTEM_SMTP_USERNAME": "admin@sics.co.za",
    "SYSTEM_SMTP_PASSWORD": "Oyintando@33",
    "SYSTEM_SMTP_USE_TLS": "true",
    "SYSTEM_SMTP_USE_SSL": "false",
    
    # Email Settings
    "EMAIL_FROM_ADDRESS": "admin@sics.co.za",
    "EMAIL_FROM_NAME": "Oyi Lead Generator",
    
    # Contact Emails
    "SALES_EMAIL": "sales@sics.co.za",
    "SALES_CONTACT_EMAIL": "sales@sics.co.za",
    "SUPPORT_EMAIL": "support@sics.co.za",
    
    # Admin Notifications
    "ADMIN_NOTIFICATION_EMAILS": "asiphe.pamana@sics.co.za,lawrence@sics.co.za",
    
    # Frontend URL
    "FRONTEND_URL": "http://192.168.0.116:3000",
}

def generate_encryption_key():
    """Generate a secure random encryption key"""
    return secrets.token_urlsafe(32)

def read_env_file(filepath):
    """Read existing .env file into a dict"""
    env_dict = {}
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_dict[key.strip()] = value.strip()
    return env_dict

def write_env_file(filepath, env_dict):
    """Write env dict back to file"""
    with open(filepath, 'w') as f:
        f.write("# ============================================\n")
        f.write("# OYI LEAD GENERATOR - ENVIRONMENT VARIABLES\n")
        f.write("# ============================================\n\n")
        
        # Group related settings
        groups = {
            "DATABASE": ["DATABASE_URL"],
            "SECURITY": ["SECRET_KEY", "ALGORITHM", "ACCESS_TOKEN_EXPIRE_MINUTES"],
            "REDIS": ["REDIS_URL"],
            "SYSTEM_SMTP": [
                "SYSTEM_SMTP_HOST", "SYSTEM_SMTP_PORT", "SYSTEM_SMTP_USERNAME",
                "SYSTEM_SMTP_PASSWORD", "SYSTEM_SMTP_USE_TLS", "SYSTEM_SMTP_USE_SSL"
            ],
            "EMAIL_SETTINGS": ["EMAIL_FROM_NAME", "EMAIL_FROM_ADDRESS", "EMAIL_REPLY_TO"],
            "CONTACT_EMAILS": ["SALES_EMAIL", "SALES_CONTACT_EMAIL", "SUPPORT_EMAIL"],
            "ADMIN_NOTIFICATIONS": ["ADMIN_NOTIFICATION_EMAILS"],
            "FRONTEND": ["FRONTEND_URL"],
            "ENCRYPTION": ["ENCRYPTION_SECRET_KEY"],
        }
        
        written_keys = set()
        
        for group_name, keys in groups.items():
            group_written = False
            for key in keys:
                if key in env_dict:
                    if not group_written:
                        f.write(f"# {group_name}\n")
                        group_written = True
                    f.write(f"{key}={env_dict[key]}\n")
                    written_keys.add(key)
            if group_written:
                f.write("\n")
        
        # Write remaining keys
        remaining = {k: v for k, v in env_dict.items() if k not in written_keys}
        if remaining:
            f.write("# OTHER SETTINGS\n")
            for key, value in remaining.items():
                f.write(f"{key}={value}\n")

def main():
    env_file = Path(".env")
    
    print("=" * 70)
    print("  UPDATE .ENV FILE WITH EMAIL CONFIGURATION")
    print("=" * 70)
    
    # Read existing .env
    print("\n📖 Reading existing .env file...")
    env_dict = read_env_file(env_file)
    print(f"   Found {len(env_dict)} existing settings")
    
    # Update with new configuration
    print("\n📝 Updating email configuration...")
    updated_count = 0
    added_count = 0
    
    for key, value in CONFIG.items():
        if key in env_dict:
            if env_dict[key] != value:
                print(f"   ✏️  Updating {key}")
                env_dict[key] = value
                updated_count += 1
            else:
                print(f"   ✓  {key} already correct")
        else:
            print(f"   ➕ Adding {key}")
            env_dict[key] = value
            added_count += 1
    
    # Generate encryption key if not exists
    if "ENCRYPTION_SECRET_KEY" not in env_dict or env_dict["ENCRYPTION_SECRET_KEY"] == "your-random-secret-key-min-32-chars":
        encryption_key = generate_encryption_key()
        env_dict["ENCRYPTION_SECRET_KEY"] = encryption_key
        print(f"   🔐 Generated new encryption key")
        added_count += 1
    else:
        print(f"   ✓  Encryption key already set")
    
    # Backup existing .env
    if env_file.exists():
        backup_file = Path(".env.backup")
        print(f"\n💾 Creating backup: .env.backup")
        with open(env_file, 'r') as src, open(backup_file, 'w') as dst:
            dst.write(src.read())
    
    # Write updated .env
    print(f"\n💾 Writing updated .env file...")
    write_env_file(env_file, env_dict)
    
    print("\n" + "=" * 70)
    print("  SUMMARY")
    print("=" * 70)
    print(f"\n✅ Configuration updated successfully!")
    print(f"   📝 Added: {added_count}")
    print(f"   ✏️  Updated: {updated_count}")
    print(f"   ✓  Total settings: {len(env_dict)}")
    
    print("\n📋 Email Configuration:")
    print(f"   System SMTP: {env_dict.get('SYSTEM_SMTP_USERNAME')}")
    print(f"   Sales Email: {env_dict.get('SALES_EMAIL')}")
    print(f"   Admin Notifications: {env_dict.get('ADMIN_NOTIFICATION_EMAILS')}")
    print(f"   Frontend URL: {env_dict.get('FRONTEND_URL')}")
    print(f"   Encryption Key: {'✓ Set' if env_dict.get('ENCRYPTION_SECRET_KEY') else '✗ Missing'}")
    
    print("\n" + "=" * 70)
    print("  NEXT STEPS")
    print("=" * 70)
    print("\n1. Run password encryption:")
    print("   ./venv/bin/python encrypt_existing_passwords.py")
    print("\n2. Restart services:")
    print("   ./start-all.sh")
    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()
