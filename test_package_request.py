#!/usr/bin/env python3
"""
Test Package Request Functionality
Diagnoses issues with package request creation
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from sqlalchemy import inspect
from app.core.database import SessionLocal, engine
from app.models.package_request import PackageRequest, RequestStatus
from app.models.package import Package
from app.models.user import User

def check_table_exists():
    """Check if package_requests table exists"""
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    print("\n" + "=" * 60)
    print("📋 DATABASE TABLES CHECK")
    print("=" * 60)
    
    if "package_requests" in tables:
        print("✅ package_requests table EXISTS")
        
        # Check columns
        columns = inspector.get_columns("package_requests")
        print("\n📊 Table Columns:")
        for col in columns:
            print(f"   • {col['name']}: {col['type']}")
        
        return True
    else:
        print("❌ package_requests table DOES NOT EXIST")
        print("\n💡 Available tables:")
        for table in tables:
            print(f"   • {table}")
        return False

def check_packages():
    """Check if packages exist"""
    db = SessionLocal()
    try:
        packages = db.query(Package).all()
        print("\n" + "=" * 60)
        print("📦 PACKAGES CHECK")
        print("=" * 60)
        
        if packages:
            print(f"✅ Found {len(packages)} packages:")
            for pkg in packages:
                print(f"   • ID: {pkg.id}, Name: {pkg.display_name}, Active: {pkg.is_active}")
        else:
            print("❌ No packages found in database")
            print("💡 Run: python3 -c 'from app.api.v1.packages import seed_default_packages'")
        
        return len(packages) > 0
    finally:
        db.close()

def check_users():
    """Check if users exist"""
    db = SessionLocal()
    try:
        users = db.query(User).limit(5).all()
        print("\n" + "=" * 60)
        print("👥 USERS CHECK")
        print("=" * 60)
        
        if users:
            print(f"✅ Found {len(users)} users (showing first 5):")
            for user in users:
                print(f"   • ID: {user.id}, Email: {user.email}, Role: {user.role}")
        else:
            print("❌ No users found in database")
        
        return len(users) > 0
    finally:
        db.close()

def test_create_request():
    """Test creating a package request"""
    db = SessionLocal()
    try:
        print("\n" + "=" * 60)
        print("🧪 TEST PACKAGE REQUEST CREATION")
        print("=" * 60)
        
        # Get first user and package
        user = db.query(User).first()
        package = db.query(Package).first()
        
        if not user:
            print("❌ Cannot test: No users in database")
            return False
        
        if not package:
            print("❌ Cannot test: No packages in database")
            return False
        
        print(f"\n📝 Creating test request:")
        print(f"   User: {user.email} (ID: {user.id})")
        print(f"   Package: {package.display_name} (ID: {package.id})")
        
        # Check for existing request
        existing = db.query(PackageRequest).filter(
            PackageRequest.user_id == user.id,
            PackageRequest.package_id == package.id
        ).first()
        
        if existing:
            print(f"\n⚠️  Existing request found:")
            print(f"   ID: {existing.id}")
            print(f"   Status: {existing.status}")
            print(f"   Requested at: {existing.requested_at}")
            return True
        
        # Create new request
        request = PackageRequest(
            user_id=user.id,
            package_id=package.id,
            status=RequestStatus.PENDING
        )
        
        db.add(request)
        db.commit()
        db.refresh(request)
        
        print(f"\n✅ Request created successfully!")
        print(f"   Request ID: {request.id}")
        print(f"   Status: {request.status}")
        print(f"   Requested at: {request.requested_at}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error creating request: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

def check_existing_requests():
    """Check existing package requests"""
    db = SessionLocal()
    try:
        requests = db.query(PackageRequest).all()
        print("\n" + "=" * 60)
        print("📋 EXISTING PACKAGE REQUESTS")
        print("=" * 60)
        
        if requests:
            print(f"✅ Found {len(requests)} package requests:")
            for req in requests:
                user_email = req.user.email if req.user else "Unknown"
                pkg_name = req.package.display_name if req.package else "Unknown"
                print(f"\n   Request ID: {req.id}")
                print(f"   User: {user_email}")
                print(f"   Package: {pkg_name}")
                print(f"   Status: {req.status}")
                print(f"   Requested: {req.requested_at}")
        else:
            print("ℹ️  No package requests found")
        
        return len(requests)
    finally:
        db.close()

def main():
    print("\n" + "=" * 60)
    print("🔍 PACKAGE REQUEST DIAGNOSTIC TOOL")
    print("=" * 60)
    
    # Check table exists
    table_exists = check_table_exists()
    
    if not table_exists:
        print("\n" + "=" * 60)
        print("❌ CRITICAL: package_requests table missing!")
        print("=" * 60)
        print("\n💡 To fix, run database migrations:")
        print("   alembic upgrade head")
        print("\nOr create table manually:")
        print("   python3 -c 'from app.core.database import Base, engine; Base.metadata.create_all(bind=engine)'")
        return
    
    # Check packages
    has_packages = check_packages()
    
    # Check users
    has_users = check_users()
    
    # Check existing requests
    request_count = check_existing_requests()
    
    # Test creation if possible
    if has_packages and has_users:
        test_create_request()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 DIAGNOSTIC SUMMARY")
    print("=" * 60)
    print(f"✅ Table exists: {table_exists}")
    print(f"✅ Packages exist: {has_packages}")
    print(f"✅ Users exist: {has_users}")
    print(f"📋 Existing requests: {request_count}")
    
    if table_exists and has_packages and has_users:
        print("\n✅ System is ready for package requests!")
        print("\n💡 To test from frontend:")
        print("   1. Login to the application")
        print("   2. Go to /pricing page")
        print("   3. Click 'Request Access' on any package")
        print("   4. Check browser console for errors")
        print("   5. Super Admin can approve at /super-admin/package-requests")
    else:
        print("\n⚠️  System not ready:")
        if not table_exists:
            print("   • Run database migrations")
        if not has_packages:
            print("   • Seed packages")
        if not has_users:
            print("   • Create test users")
    
    print("=" * 60 + "\n")

if __name__ == "__main__":
    main()
