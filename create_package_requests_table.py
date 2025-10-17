#!/usr/bin/env python3
"""
Create package_requests table
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import Base, engine
from app.models.package_request import PackageRequest

print("Creating package_requests table...")

try:
    Base.metadata.create_all(bind=engine)
    print("✅ package_requests table created successfully!")
except Exception as e:
    print(f"❌ Error creating table: {e}")
    sys.exit(1)
