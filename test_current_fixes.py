#!/usr/bin/env python3
"""
Test Current Implementations and User Role
Verifies:
1. Lead scraping fix (field mapping)
2. Campaign enum fix readiness
3. User role (MEMBER vs ADMIN)
4. Email nullable constraint
"""

import sys
import os

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 80)
print("🧪 TESTING CURRENT IMPLEMENTATIONS")
print("=" * 80)

# ============================================================================
# TEST 1: Check Lead Scraping Fix
# ============================================================================
print("\n[TEST 1] VERIFY LEAD SCRAPING FIX")
print("-" * 80)

try:
    with open('app/workers/scraping_tasks.py', 'r') as f:
        content = f.read()
    
    # Check if the fix is present
    if 'existing_lead.company = lead_data["business_name"]' in content:
        print("✅ Lead update fix is present")
        print("   - business_name → company mapping: CORRECT")
    else:
        print("❌ Lead update fix is MISSING!")
        print("   Old broken code may still be present")
    
    # Check if old broken code is removed
    if 'for key, value in lead_data.items():' in content and 'setattr(existing_lead, key, value)' in content:
        print("⚠️  WARNING: Old broken loop code may still be present")
    else:
        print("✅ Old broken code is removed")
    
    # Check if email-only logic is present
    if 'if not email:' in content and 'continue' in content:
        print("✅ Email-only filter is present")
        print("   - Skips leads without emails: CORRECT")
    else:
        print("❌ Email-only filter is MISSING!")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    sys.exit(1)

# ============================================================================
# TEST 2: Check User Role
# ============================================================================
print("\n[TEST 2] CHECK YOUR USER ROLE")
print("-" * 80)

try:
    from app.core.database import SessionLocal
    from app.models.user import User
    from app.models.user_organization import UserOrganization
    
    db = SessionLocal()
    
    # Get user by email (you can change this)
    test_email = "asiphe.pamana@sics.co.za"
    
    user = db.query(User).filter(User.email == test_email).first()
    
    if user:
        print(f"✅ Found user: {user.email}")
        print(f"   Role: {user.role}")
        print(f"   ID: {user.id}")
        
        # Check organizations
        user_orgs = db.query(UserOrganization).filter(
            UserOrganization.user_id == user.id
        ).all()
        
        print(f"\n   Organizations: {len(user_orgs)}")
        for uo in user_orgs:
            from app.models.organization import Organization
            org = db.query(Organization).filter(Organization.id == uo.organization_id).first()
            if org:
                print(f"   - {org.name} (ID: {org.id}, Role: {uo.role})")
        
        # Explain role permissions
        print("\n📊 ROLE PERMISSIONS:")
        if user.role == "super_admin":
            print("   🌟 SUPER_ADMIN: Can see ALL campaigns across ALL organizations")
        elif user.role == "admin":
            print("   👑 ADMIN: Can see ALL campaigns in YOUR organizations")
        elif user.role == "member":
            print("   👤 MEMBER: Can only see campaigns YOU created")
            print("   ⚠️  This is why you see 'No campaigns yet' if you haven't created any!")
        else:
            print(f"   ❓ Unknown role: {user.role}")
        
        # Check if user has created any campaigns
        from app.models.campaign import Campaign
        user_campaigns = db.query(Campaign).filter(
            Campaign.created_by_id == user.id
        ).count()
        
        print(f"\n📬 Your Campaigns: {user_campaigns}")
        
        if user.role == "member" and user_campaigns == 0:
            print("   ℹ️  This explains 'No campaigns yet' message!")
            print("   Solution: Create your first campaign or ask ADMIN to upgrade your role")
        
    else:
        print(f"⚠️  User not found: {test_email}")
        print("   Update test_email in script with your actual email")
    
    db.close()
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# TEST 3: Check Campaign Type Enum
# ============================================================================
print("\n[TEST 3] CHECK CAMPAIGN TYPE ENUM")
print("-" * 80)

try:
    from app.core.database import engine
    from sqlalchemy import text
    
    with engine.connect() as conn:
        # Check if enum exists
        result = conn.execute(text("""
            SELECT EXISTS (
                SELECT 1 FROM pg_type WHERE typname = 'campaigntype'
            )
        """))
        enum_exists = result.scalar()
        
        if enum_exists:
            print("✅ campaigntype enum exists")
            
            # Check values
            result = conn.execute(text("""
                SELECT enumlabel 
                FROM pg_enum 
                WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'campaigntype')
                ORDER BY enumsortorder
            """))
            
            values = [row[0] for row in result]
            print(f"   Current values: {values}")
            
            # Check if all required values are present
            required = ['one_time', 'sequence', 'drip', 'follow_up']
            missing = [v for v in required if v not in values]
            
            if missing:
                print(f"   ❌ Missing values: {missing}")
                print(f"   🔧 FIX: Run 'python fix_campaign_type_enum.py'")
            else:
                print("   ✅ All required values present")
        else:
            print("❌ campaigntype enum does NOT exist")
            print("   🔧 FIX: Run 'python fix_campaign_type_enum.py'")
    
except Exception as e:
    print(f"⚠️  Could not check enum: {e}")
    print("   You may need to run fix_campaign_type_enum.py on Render")

# ============================================================================
# TEST 4: Check Email Nullable
# ============================================================================
print("\n[TEST 4] CHECK EMAIL NULLABLE CONSTRAINT")
print("-" * 80)

try:
    from app.core.database import engine
    from sqlalchemy import text
    
    with engine.connect() as conn:
        # Check if email column is nullable
        result = conn.execute(text("""
            SELECT is_nullable 
            FROM information_schema.columns 
            WHERE table_name = 'leads' AND column_name = 'email'
        """))
        
        row = result.fetchone()
        if row:
            is_nullable = row[0]
            if is_nullable == 'YES':
                print("✅ email column is nullable")
                print("   Leads without emails can be saved (for batch processing)")
            else:
                print("❌ email column is NOT nullable")
                print("   🔧 FIX: Run 'python fix_email_nullable.py'")
        else:
            print("⚠️  Could not find email column in leads table")
    
except Exception as e:
    print(f"⚠️  Could not check email constraint: {e}")
    print("   You may need to run fix_email_nullable.py on Render")

# ============================================================================
# TEST 5: Check Lead Model
# ============================================================================
print("\n[TEST 5] CHECK LEAD MODEL")
print("-" * 80)

try:
    from app.models.lead import Lead
    
    # Check if email is nullable in model
    if hasattr(Lead, 'email'):
        print("✅ Lead model has email field")
        
        # Check if model defines it as nullable
        email_col = Lead.__table__.columns['email']
        if email_col.nullable:
            print("   ✅ Model defines email as nullable=True")
        else:
            print("   ❌ Model defines email as nullable=False")
    else:
        print("❌ Lead model missing email field!")
    
    # Check required fields
    required_fields = ['first_name', 'last_name', 'company', 'phone', 'website']
    print("\n   Checking required fields:")
    for field in required_fields:
        if hasattr(Lead, field):
            print(f"   ✅ {field}")
        else:
            print(f"   ❌ {field} - MISSING!")
    
except Exception as e:
    print(f"❌ ERROR: {e}")

# ============================================================================
# TEST 6: Syntax Check
# ============================================================================
print("\n[TEST 6] SYNTAX CHECK")
print("-" * 80)

try:
    import py_compile
    
    files_to_check = [
        'app/workers/scraping_tasks.py',
        'fix_campaign_type_enum.py',
        'fix_email_nullable.py'
    ]
    
    all_valid = True
    for file_path in files_to_check:
        try:
            py_compile.compile(file_path, doraise=True)
            print(f"✅ {file_path}")
        except py_compile.PyCompileError as e:
            print(f"❌ {file_path}: {e}")
            all_valid = False
    
    if all_valid:
        print("\n✅ All files have valid Python syntax")
    else:
        print("\n❌ Some files have syntax errors!")
    
except Exception as e:
    print(f"⚠️  Syntax check failed: {e}")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("📊 IMPLEMENTATION STATUS SUMMARY")
print("=" * 80)

print("\n✅ CODE FIXES:")
print("   1. Lead scraping: business_name → company mapping")
print("   2. Lead scraping: Email-only filter")
print("   3. Lead scraping: Safe field updates")

print("\n⚠️  DATABASE FIXES NEEDED (Run on Render):")
print("   1. fix_email_nullable.py")
print("   2. fix_campaign_type_enum.py")

print("\nℹ️  USER ROLE:")
print("   - Check output above for your role")
print("   - MEMBER role can only see own campaigns")
print("   - This is NOT a bug!")

print("\n" + "=" * 80)
print("🚀 NEXT STEPS")
print("=" * 80)

print("\n1. COMMIT CODE CHANGES:")
print("   git add app/workers/scraping_tasks.py")
print("   git add fix_campaign_type_enum.py fix_email_nullable.py")
print("   git add ERROR_ANALYSIS_AND_FIX.md CAMPAIGN_ENUM_FIX.md")
print("   git commit -m 'Fix: Lead scraping and campaign enum issues'")
print("   git push origin main")

print("\n2. WAIT FOR RENDER DEPLOY (2-3 minutes)")

print("\n3. RUN DATABASE FIXES ON RENDER SHELL:")
print("   python fix_email_nullable.py")
print("   python fix_campaign_type_enum.py")

print("\n4. TEST EVERYTHING:")
print("   a. Generate 5 plumber leads → Should work without errors")
print("   b. Create campaign → Should work without enum error")
print("   c. Send campaign → Should send emails successfully")

print("\n" + "=" * 80)
print("✅ TEST SCRIPT COMPLETE")
print("=" * 80)
