#!/usr/bin/env python3
"""
Add FAILED status to campaignstatus enum
"""
import sys
sys.path.insert(0, '.')

from sqlalchemy import text
from app.core.database import engine

print("Adding FAILED status to campaignstatus enum...")

with engine.connect() as conn:
    try:
        conn.execute(text("ALTER TYPE campaignstatus ADD VALUE 'FAILED'"))
        conn.commit()
        print("✅ FAILED status added successfully!")
    except Exception as e:
        if "already exists" in str(e):
            print("✅ FAILED status already exists")
        else:
            print(f"❌ Error: {e}")
