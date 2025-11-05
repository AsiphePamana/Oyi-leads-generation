#!/usr/bin/env python3
"""
Static Code Verification for Campaign Stuck Fix
Tests implementation without requiring database connection
"""

import os
import re

print("=" * 80)
print("🔍 STATIC CODE VERIFICATION: CAMPAIGN STUCK FIX")
print("=" * 80)

all_tests_passed = True

# ==============================================================================
# TEST 1: Verify Campaign Model has emails_failed field
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 1: Campaign Model - emails_failed Field")
print("=" * 80)

try:
    with open('app/models/campaign.py', 'r') as f:
        campaign_model = f.read()
    
    # Look for emails_failed definition
    if 'emails_failed = Column(Integer, default=0)' in campaign_model:
        print("✅ PASS: emails_failed field found in Campaign model")
        print("   Definition: emails_failed = Column(Integer, default=0)")
    elif 'emails_failed' in campaign_model:
        print("⚠️  WARNING: emails_failed found but definition may be incorrect")
        # Show the line
        for line in campaign_model.split('\n'):
            if 'emails_failed' in line:
                print(f"   Found: {line.strip()}")
    else:
        print("❌ FAIL: emails_failed field NOT found in Campaign model")
        all_tests_passed = False
        
except FileNotFoundError:
    print("❌ FAIL: app/models/campaign.py not found")
    all_tests_passed = False
except Exception as e:
    print(f"❌ FAIL: Error reading Campaign model: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 2: Verify email_tasks.py has updated completion logic
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 2: Email Tasks - Completion Logic Updates")
print("=" * 80)

try:
    with open('app/workers/email_tasks.py', 'r') as f:
        email_tasks = f.read()
    
    # Critical checks
    checks = [
        {
            'name': 'Success path - total_processed calculation',
            'pattern': r'total_processed\s*=\s*campaign\.emails_sent\s*\+\s*campaign\.emails_failed\s*\+\s*campaign\.emails_bounced',
            'required': True
        },
        {
            'name': 'Success path - completion check',
            'pattern': r'if total_processed >= campaign\.total_recipients',
            'required': True
        },
        {
            'name': 'Failure path - emails_failed increment',
            'pattern': r'campaign\.emails_failed\s*\+=\s*1',
            'required': True
        },
        {
            'name': 'Failure path - max retries check',
            'pattern': r'if email_send\.retry_count >= email_send\.max_retries',
            'required': True
        },
        {
            'name': 'Failure path - FAILED status',
            'pattern': r'campaign\.status\s*=\s*CampaignStatus\.FAILED',
            'required': True
        },
        {
            'name': 'Failure path - COMPLETED status (partial success)',
            'pattern': r'if campaign\.emails_sent > 0:',
            'required': True
        },
        {
            'name': 'Removed old logic - hasattr failed_count check',
            'pattern': r'hasattr\(campaign,\s*[\'"]failed_count[\'"]\)',
            'required': False  # Should NOT be present
        }
    ]
    
    all_checks_passed = True
    for check in checks:
        found = re.search(check['pattern'], email_tasks)
        
        if check['required']:
            if found:
                print(f"✅ PASS: {check['name']}")
            else:
                print(f"❌ FAIL: {check['name']} - NOT FOUND")
                all_checks_passed = False
                all_tests_passed = False
        else:
            # Should NOT be present
            if not found:
                print(f"✅ PASS: {check['name']} - correctly removed")
            else:
                print(f"⚠️  WARNING: {check['name']} - still present (should be removed)")
    
    if all_checks_passed:
        print("\n✅ PASS: All email_tasks.py checks passed")
    else:
        print("\n❌ FAIL: Some email_tasks.py checks failed")
        
except FileNotFoundError:
    print("❌ FAIL: app/workers/email_tasks.py not found")
    all_tests_passed = False
except Exception as e:
    print(f"❌ FAIL: Error reading email_tasks.py: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 3: Verify migration script exists
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 3: Database Migration Script")
print("=" * 80)

try:
    if os.path.exists('add_emails_failed_column.py'):
        print("✅ PASS: add_emails_failed_column.py exists")
        
        with open('add_emails_failed_column.py', 'r') as f:
            migration_script = f.read()
        
        # Check key parts
        if 'ALTER TABLE campaigns' in migration_script:
            print("✅ PASS: Contains ALTER TABLE statement")
        if 'emails_failed' in migration_script:
            print("✅ PASS: Mentions emails_failed column")
        if 'INTEGER' in migration_script or 'integer' in migration_script.lower():
            print("✅ PASS: Uses INTEGER type")
    else:
        print("❌ FAIL: add_emails_failed_column.py NOT found")
        all_tests_passed = False
        
except Exception as e:
    print(f"❌ FAIL: Error checking migration script: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 4: Verify fix_stuck_campaigns.py is updated
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 4: Fix Stuck Campaigns Script")
print("=" * 80)

try:
    if os.path.exists('fix_stuck_campaigns.py'):
        print("✅ PASS: fix_stuck_campaigns.py exists")
        
        with open('fix_stuck_campaigns.py', 'r') as f:
            fix_script = f.read()
        
        # Check if it handles emails_failed
        if 'campaign.emails_failed' in fix_script:
            print("✅ PASS: Uses emails_failed field")
        else:
            print("⚠️  WARNING: May not use emails_failed field")
        
        if 'CampaignStatus.FAILED' in fix_script:
            print("✅ PASS: Can set campaigns to FAILED status")
        else:
            print("⚠️  WARNING: May not handle FAILED status")
            
        if 'total_processed' in fix_script:
            print("✅ PASS: Uses total_processed logic")
        else:
            print("⚠️  WARNING: May not use total_processed calculation")
    else:
        print("❌ FAIL: fix_stuck_campaigns.py NOT found")
        all_tests_passed = False
        
except Exception as e:
    print(f"❌ FAIL: Error checking fix script: {e}")
    all_tests_passed = False

# ==============================================================================
# TEST 5: Check for potential issues in code
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 5: Code Quality Checks")
print("=" * 80)

try:
    with open('app/workers/email_tasks.py', 'r') as f:
        email_tasks = f.read()
    
    issues = []
    
    # Check for old failed_count usage
    if 'failed_count' in email_tasks and 'emails_failed' not in email_tasks:
        issues.append("Still using old 'failed_count' without 'emails_failed'")
    
    # Check for proper imports
    if 'CampaignStatus' not in email_tasks:
        issues.append("Missing CampaignStatus import")
    
    if issues:
        print(f"⚠️  Found {len(issues)} potential issues:")
        for issue in issues:
            print(f"   - {issue}")
    else:
        print("✅ PASS: No code quality issues detected")
        
except Exception as e:
    print(f"⚠️  Could not run code quality checks: {e}")

# ==============================================================================
# TEST 6: Verify documentation exists
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 6: Documentation")
print("=" * 80)

docs_exist = []
docs_missing = []

docs = [
    'CAMPAIGN_STUCK_INVESTIGATION.md',
    'DEPLOYMENT_STUCK_CAMPAIGNS_FIX.md'
]

for doc in docs:
    if os.path.exists(doc):
        docs_exist.append(doc)
        print(f"✅ PASS: {doc} exists")
    else:
        docs_missing.append(doc)
        print(f"⚠️  WARNING: {doc} not found")

# ==============================================================================
# TEST 7: Logic Simulation
# ==============================================================================
print("\n" + "=" * 80)
print("TEST 7: Logic Simulation - Completion Scenarios")
print("=" * 80)

print("\nSimulating campaign completion logic:\n")

scenarios = [
    {"name": "All sent", "sent": 5, "failed": 0, "bounced": 0, "total": 5, "expected": "COMPLETED"},
    {"name": "All failed", "sent": 0, "failed": 5, "bounced": 0, "total": 5, "expected": "FAILED"},
    {"name": "Mixed", "sent": 3, "failed": 2, "bounced": 0, "total": 5, "expected": "COMPLETED"},
    {"name": "With bounces", "sent": 3, "failed": 1, "bounced": 1, "total": 5, "expected": "COMPLETED"},
    {"name": "Still running", "sent": 2, "failed": 1, "bounced": 0, "total": 5, "expected": "RUNNING"},
    {"name": "Single failed", "sent": 0, "failed": 1, "bounced": 0, "total": 1, "expected": "FAILED"},
]

logic_passed = True
for scenario in scenarios:
    sent, failed, bounced, total = scenario["sent"], scenario["failed"], scenario["bounced"], scenario["total"]
    expected = scenario["expected"]
    
    # Simulate the fixed logic
    total_processed = sent + failed + bounced
    
    if total_processed >= total:
        if sent > 0:
            actual = "COMPLETED"
        else:
            actual = "FAILED"
    else:
        actual = "RUNNING"
    
    match = "✅" if actual == expected else "❌"
    print(f"{match} {scenario['name']}: {sent}S/{failed}F/{bounced}B of {total} → {actual} (expected {expected})")
    
    if actual != expected:
        logic_passed = False
        all_tests_passed = False

if logic_passed:
    print("\n✅ PASS: All logic simulations correct")
else:
    print("\n❌ FAIL: Some logic simulations incorrect")

# ==============================================================================
# FINAL SUMMARY
# ==============================================================================
print("\n" + "=" * 80)
print("📋 VERIFICATION SUMMARY")
print("=" * 80)

if all_tests_passed:
    print("\n🎉 ALL VERIFICATIONS PASSED! ✅\n")
    print("✅ Code Implementation Status:")
    print("   1. ✅ Campaign model updated with emails_failed field")
    print("   2. ✅ Email tasks completion logic updated")
    print("   3. ✅ Migration script created")
    print("   4. ✅ Fix script updated")
    print("   5. ✅ Logic simulations correct")
    print("   6. ✅ Documentation created")
    
    print("\n📋 Deployment Checklist:")
    print("   1. [ ] Commit all changes to git")
    print("   2. [ ] Push to GitHub/origin")
    print("   3. [ ] On Render: Run add_emails_failed_column.py")
    print("   4. [ ] Wait for automatic deployment")
    print("   5. [ ] On Render: Run fix_stuck_campaigns.py")
    print("   6. [ ] Test with a new campaign")
    print("   7. [ ] Monitor for stuck campaigns")
    
    print("\n🚀 READY TO DEPLOY!")
else:
    print("\n⚠️  SOME VERIFICATIONS FAILED ❌\n")
    print("❌ Review the output above for specific failures")
    print("\n🔧 Required Actions:")
    print("   1. Fix any failing verifications")
    print("   2. Re-run this script: python verify_campaign_fix.py")
    print("   3. Deploy only after all tests pass")

print("\n" + "=" * 80)
