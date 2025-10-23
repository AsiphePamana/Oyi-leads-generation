#!/usr/bin/env python3
"""Check campaigns in database"""

from app.core.database import engine
from sqlalchemy import text

def check_campaigns():
    """Check what campaigns exist"""
    
    with engine.connect() as conn:
        # Check campaigns
        result = conn.execute(text("""
            SELECT id, name, campaign_type, status 
            FROM campaigns 
            LIMIT 10
        """))
        
        campaigns = list(result)
        
        print(f"\n📋 Found {len(campaigns)} campaigns:\n")
        
        if campaigns:
            for row in campaigns:
                print(f"  ID: {row[0]}")
                print(f"  Name: {row[1]}")
                print(f"  Type: {row[2]}")
                print(f"  Status: {row[3]}")
                print()
        else:
            print("  No campaigns found")
        
        # Check enum values
        result = conn.execute(text("""
            SELECT enumlabel 
            FROM pg_enum 
            WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaigntype')
            ORDER BY enumsortorder
        """))
        
        types = [row[0] for row in result]
        print(f"\n📊 campaigntype enum values: {types}")
        
        result = conn.execute(text("""
            SELECT enumlabel 
            FROM pg_enum 
            WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaignstatus')
            ORDER BY enumsortorder
        """))
        
        statuses = [row[0] for row in result]
        print(f"📊 campaignstatus enum values: {statuses}\n")

if __name__ == "__main__":
    check_campaigns()
