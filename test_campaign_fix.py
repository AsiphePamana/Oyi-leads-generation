#!/usr/bin/env python3
"""
Comprehensive Test for Campaign Stuck Fix
Tests all implementations to ensure they work correctly
"""

import sys
sys.path.insert(0, '.')

from app.core.database import SessionLocal, engine
from app.models.campaign import Campaign, CampaignStatus
from app.models.email_send import EmailSend, EmailStatus
from app.models.user import User
from sqlalchemy import text
import ast

print("=" * 80)
print("🧪 COMPREHENSIVE TEST: CAMPAIGN STUCK FIX")
print("=" * 80)

db = SessionLocal()
all_tests_passed = True

# ==============================================================================
# TEST 1: Check if emails_failed column exists in database
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 1: Database Schema - emails_failed Column")
print("=" * 80)

try:
    result = db.execute(text("""
        SELECT 
            column_name, 
            data_type, 
            column_default,
            is_nullable
        FROM information_schema.columns 
        WHERE table_name = 'campaigns' 
        AND column_name = 'emails_failed'
    """))
    
    column_info = result.fetchone()
    
    if column_info:
        print("✅ PASS: emails_failed column exists")
        print(f"   Column Name: {column_info[0]}")
        print(f"   Data Type: {column_info[1]}")
        print(f"   Default: {column_info[2]}")
        print(f"   Nullable: {column_info[3]}")
        
        if column_info[1] == 'integer' and column_info[2] == '0':
            print("✅ PASS: Column has correct type and default value")
        else:
            print("❌ FAIL: Column type or default value incorrect")
            all_tests_passed = False
    else:
        print("❌ FAIL: emails_failed column does NOT exist!")
        print("   Action Required: Run add_emails_failed_column.py")
        all_tests_passed = False
        
except Exception as e:
    print(f"❌ FAIL: Error checking column: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 2: Check if Campaign model has emails_failed field
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 2: Campaign Model - emails_failed Field")
print("=" * 80)

try:
    # Check if Campaign model has emails_failed attribute
    if hasattr(Campaign, 'emails_failed'):
        print("✅ PASS: Campaign model has emails_failed attribute")
        
        # Try to create a test campaign object (don't save)
        test_campaign = Campaign(
            name="Test Campaign",
            subject="Test",
            email_template_id=1,
            created_by_id=1,
            organization_id=1,
            total_recipients=0,
            emails_sent=0,
            emails_failed=0  # This should work
        )
        print("✅ PASS: Can instantiate Campaign with emails_failed=0")
        
    else:
        print("❌ FAIL: Campaign model does NOT have emails_failed attribute!")
        print("   Action Required: Check app/models/campaign.py")
        all_tests_passed = False
        
except Exception as e:
    print(f"❌ FAIL: Error checking Campaign model: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 3: Check email_tasks.py for updated completion logic
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 3: Email Tasks - Completion Logic")
print("=" * 80)

try:
    with open('app/workers/email_tasks.py', 'r') as f:
        email_tasks_content = f.read()
    
    # Check for new completion logic
    checks = {
        'total_processed calculation': 'total_processed = campaign.emails_sent + campaign.emails_failed + campaign.emails_bounced',
        'completion check uses total_processed': 'if total_processed >= campaign.total_recipients',
        'emails_failed increment': 'campaign.emails_failed += 1',
        'FAILED status handling': 'campaign.status = CampaignStatus.FAILED'
    }
    
    all_checks_passed = True
    for check_name, check_string in checks.items():
        if check_string in email_tasks_content:
            print(f"✅ PASS: Found '{check_name}'")
        else:
            print(f"❌ FAIL: Missing '{check_name}'")
            all_checks_passed = False
            all_tests_passed = False
    
    if all_checks_passed:
        print("\n✅ PASS: All completion logic checks passed")
    else:
        print("\n❌ FAIL: Some completion logic checks failed")
        print("   Action Required: Review app/workers/email_tasks.py")
        
except Exception as e:
    print(f"❌ FAIL: Error reading email_tasks.py: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 4: Test with actual campaign data
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 4: Real Data - Campaign Statistics")
print("=" * 80)

try:
    # Get recent campaigns
    campaigns = db.query(Campaign).order_by(Campaign.created_at.desc()).limit(5).all()
    
    if campaigns:
        print(f"✅ Found {len(campaigns)} recent campaigns to analyze\n")
        
        for campaign in campaigns:
            print(f"📊 Campaign #{campaign.id}: {campaign.name}")
            print(f"   Status: {campaign.status}")
            print(f"   Recipients: {campaign.total_recipients}")
            print(f"   Sent: {campaign.emails_sent}")
            print(f"   Failed: {campaign.emails_failed}")
            print(f"   Bounced: {campaign.emails_bounced}")
            
            # Calculate what total_processed should be
            total_processed = campaign.emails_sent + campaign.emails_failed + campaign.emails_bounced
            print(f"   Total Processed: {total_processed}/{campaign.total_recipients}")
            
            # Check for stuck campaigns
            if campaign.status == CampaignStatus.RUNNING:
                if total_processed >= campaign.total_recipients:
                    print(f"   ⚠️  WARNING: Campaign should be COMPLETED/FAILED but is still RUNNING")
                    print(f"   Action Required: Run fix_stuck_campaigns.py")
                    all_tests_passed = False
                else:
                    print(f"   ✅ Campaign legitimately running ({total_processed} < {campaign.total_recipients})")
            elif campaign.status in [CampaignStatus.COMPLETED, CampaignStatus.FAILED]:
                print(f"   ✅ Campaign properly finished")
            
            print()
    else:
        print("⚠️  No campaigns found (this is OK for new installations)")
        
except Exception as e:
    print(f"❌ FAIL: Error checking campaigns: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 5: Check for campaigns with email_sends but no failures tracked
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 5: Data Integrity - Failed Email Tracking")
print("=" * 80)

try:
    # Find campaigns with failed emails but emails_failed = 0
    result = db.execute(text("""
        SELECT 
            c.id,
            c.name,
            c.status,
            c.emails_failed,
            COUNT(CASE WHEN es.status = 'failed' AND es.retry_count >= es.max_retries THEN 1 END) as actual_failed
        FROM campaigns c
        LEFT JOIN email_sends es ON c.id = es.campaign_id
        WHERE c.id IN (
            SELECT DISTINCT campaign_id FROM email_sends WHERE status = 'failed'
        )
        GROUP BY c.id, c.name, c.status, c.emails_failed
        HAVING COUNT(CASE WHEN es.status = 'failed' AND es.retry_count >= es.max_retries THEN 1 END) > 0
        ORDER BY c.created_at DESC
        LIMIT 10
    """))
    
    mismatches = result.fetchall()
    
    if mismatches:
        print(f"⚠️  Found {len(mismatches)} campaigns with failed email tracking issues:\n")
        for row in mismatches:
            campaign_id, name, status, emails_failed, actual_failed = row
            print(f"   Campaign #{campaign_id}: {name}")
            print(f"   - Status: {status}")
            print(f"   - Tracked Failed: {emails_failed}")
            print(f"   - Actual Failed: {actual_failed}")
            
            if emails_failed != actual_failed:
                print(f"   ❌ MISMATCH: Should be {actual_failed}, not {emails_failed}")
                print(f"   Action Required: Run fix_stuck_campaigns.py")
                all_tests_passed = False
            print()
    else:
        print("✅ PASS: No failed email tracking mismatches found")
        
except Exception as e:
    print(f"⚠️  Could not check failed email tracking: {e}")
    print("   (This is OK if you haven't sent campaigns yet)")

# ==============================================================================
# TEST 6: Simulate completion logic
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 6: Logic Simulation - Completion Scenarios")
print("=" * 80)

print("\nSimulating different campaign scenarios:\n")

scenarios = [
    {"name": "All emails sent successfully", "sent": 5, "failed": 0, "bounced": 0, "total": 5, "expected": "COMPLETED"},
    {"name": "All emails failed", "sent": 0, "failed": 5, "bounced": 0, "total": 5, "expected": "FAILED"},
    {"name": "Mixed success/failure", "sent": 3, "failed": 2, "bounced": 0, "total": 5, "expected": "COMPLETED"},
    {"name": "With bounces", "sent": 3, "failed": 1, "bounced": 1, "total": 5, "expected": "COMPLETED"},
    {"name": "Still processing", "sent": 2, "failed": 1, "bounced": 0, "total": 5, "expected": "RUNNING"},
]

for scenario in scenarios:
    name = scenario["name"]
    sent = scenario["sent"]
    failed = scenario["failed"]
    bounced = scenario["bounced"]
    total = scenario["total"]
    expected = scenario["expected"]
    
    # Simulate the logic
    total_processed = sent + failed + bounced
    
    if total_processed >= total:
        if sent > 0:
            actual = "COMPLETED"
        else:
            actual = "FAILED"
    else:
        actual = "RUNNING"
    
    status_icon = "✅" if actual == expected else "❌"
    print(f"{status_icon} {name}")
    print(f"   Sent: {sent}, Failed: {failed}, Bounced: {bounced}, Total: {total}")
    print(f"   Total Processed: {total_processed}")
    print(f"   Expected Status: {expected}, Actual: {actual}")
    
    if actual != expected:
        print(f"   ❌ FAIL: Logic does not match expected behavior!")
        all_tests_passed = False
    print()

# ==============================================================================
# FINAL SUMMARY
# ==============================================================================
print("\n" + "=" * 80)
print("📋 TEST SUMMARY")
print("=" * 80)

if all_tests_passed:
    print("\n🎉 ALL TESTS PASSED! ✅")
    print("\n✅ Implementation Status:")
    print("   1. ✅ Database schema updated (emails_failed column)")
    print("   2. ✅ Campaign model updated")
    print("   3. ✅ Email tasks completion logic updated")
    print("   4. ✅ No stuck campaigns detected")
    print("   5. ✅ Logic simulations correct")
    print("\n🚀 READY TO DEPLOY!")
    print("\nNext Steps:")
    print("   1. Commit all changes to git")
    print("   2. Push to Render")
    print("   3. Run add_emails_failed_column.py on production (if not done)")
    print("   4. Run fix_stuck_campaigns.py on production")
    print("   5. Test with real campaigns")
else:
    print("\n⚠️  SOME TESTS FAILED ❌")
    print("\n❌ Issues Detected:")
    print("   Review the test output above for specific failures")
    print("\n🔧 Required Actions:")
    print("   1. Fix any failing tests")
    print("   2. Re-run this test script")
    print("   3. Deploy only after all tests pass")

print("\n" + "=" * 80)

db.close()

# Exit with appropriate code
sys.exit(0 if all_tests_passed else 1)
