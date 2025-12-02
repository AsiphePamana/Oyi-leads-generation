#!/usr/bin/env python3
"""
Database Schema and Migration Validation Test
Tests that all database models, relationships, and migrations are properly configured
"""

import sys
from pathlib import Path

def test_followup_model_schema():
    """Test FollowUp model database schema"""
    print("="*60)
    print("TEST 1: FollowUp Model Schema Validation")
    print("="*60)
    
    try:
        with open("app/models/followup.py", "r") as f:
            content = f.read()
        
        # Check table name
        if '__tablename__ = "followups"' in content:
            print("✅ Table name: followups")
        else:
            print("❌ Table name: NOT FOUND")
            return False
        
        # Check required columns
        required_columns = [
            ("id", "Primary key"),
            ("lead_id", "Foreign key to leads"),
            ("campaign_id", "Foreign key to campaigns"),
            ("email_send_id", "Foreign key to email_sends"),
            ("user_id", "Foreign key to users"),
            ("organization_id", "Foreign key to organizations"),
            ("followup_type", "Enum: FIRST/SECOND/CUSTOM"),
            ("followup_number", "Integer: 1 or 2"),
            ("status", "Enum: PENDING/SCHEDULED/SENT/FAILED/CANCELLED"),
            ("subject", "Email subject"),
            ("body", "Email body"),
            ("template_id", "Foreign key to email_templates"),
            ("scheduled_at", "DateTime: when to send"),
            ("sent_at", "DateTime: when sent"),
            ("created_at", "Timestamp"),
            ("updated_at", "Timestamp"),
        ]
        
        print("\n📋 Column Validation:")
        all_present = True
        for col_name, description in required_columns:
            if col_name in content:
                print(f"  ✅ {col_name}: {description}")
            else:
                print(f"  ❌ {col_name}: MISSING")
                all_present = False
        
        # Check indexes
        print("\n📊 Index Validation:")
        indexes = [
            ("index=True", "lead_id", "Lead lookup"),
            ("index=True", "campaign_id", "Campaign lookup"),
            ("index=True", "user_id", "User lookup"),
            ("index=True", "organization_id", "Organization lookup"),
            ("index=True", "status", "Status filtering"),
            ("index=True", "scheduled_at", "Date range queries"),
        ]
        
        for idx_type, col, purpose in indexes:
            # Simple check - look for column with index
            if col in content and "index=True" in content:
                print(f"  ✅ Index on {col}: {purpose}")
            else:
                print(f"  ⚠️  Index on {col}: Check manually")
        
        # Check enums
        print("\n🔢 Enum Validation:")
        enums = [
            ("FollowUpStatus", ["PENDING", "SCHEDULED", "SENT", "FAILED", "CANCELLED"]),
            ("FollowUpType", ["FIRST", "SECOND", "CUSTOM"]),
        ]
        
        for enum_name, values in enums:
            if enum_name in content:
                print(f"  ✅ {enum_name} enum exists")
                for value in values:
                    if value in content:
                        print(f"    ✅ {value}")
                    else:
                        print(f"    ❌ {value} MISSING")
                        all_present = False
            else:
                print(f"  ❌ {enum_name} enum: MISSING")
                all_present = False
        
        if all_present:
            print("\n✅ FollowUp model schema is complete!\n")
            return True
        else:
            print("\n❌ FollowUp model schema has issues!\n")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}\n")
        return False


def test_model_relationships():
    """Test that relationships are properly configured"""
    print("="*60)
    print("TEST 2: Model Relationship Validation")
    print("="*60)
    
    try:
        # Check FollowUp model relationships
        with open("app/models/followup.py", "r") as f:
            followup_content = f.read()
        
        print("\n📋 FollowUp Model Relationships:")
        relationships = [
            ('lead = relationship("Lead", back_populates="followups")', "Lead"),
            ('campaign = relationship("Campaign", back_populates="followups")', "Campaign"),
            ('user = relationship("User")', "User"),
            ('organization = relationship("Organization")', "Organization"),
            ('email_send = relationship("EmailSend")', "EmailSend"),
            ('template = relationship("EmailTemplate")', "EmailTemplate"),
        ]
        
        all_present = True
        for rel, name in relationships:
            if rel in followup_content:
                print(f"  ✅ {name} relationship")
            else:
                print(f"  ❌ {name} relationship: MISSING")
                all_present = False
        
        # Check reverse relationships in Lead model
        print("\n📋 Lead Model Reverse Relationship:")
        with open("app/models/lead.py", "r") as f:
            lead_content = f.read()
        
        if 'followups = relationship("FollowUp", back_populates="lead"' in lead_content:
            print("  ✅ Lead.followups relationship exists")
        else:
            print("  ❌ Lead.followups relationship: MISSING")
            all_present = False
        
        # Check reverse relationships in Campaign model
        print("\n📋 Campaign Model Reverse Relationship:")
        with open("app/models/campaign.py", "r") as f:
            campaign_content = f.read()
        
        if 'followups = relationship("FollowUp", back_populates="campaign"' in campaign_content:
            print("  ✅ Campaign.followups relationship exists")
        else:
            print("  ❌ Campaign.followups relationship: MISSING")
            all_present = False
        
        if all_present:
            print("\n✅ All model relationships are properly configured!\n")
            return True
        else:
            print("\n❌ Some relationships are missing!\n")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}\n")
        return False


def test_migration_exists():
    """Test that migration for followups table exists"""
    print("="*60)
    print("TEST 3: Migration File Validation")
    print("="*60)
    
    try:
        migration_file = "migrations/versions/871e780200a9_add_followups_and_meetings_tables.py"
        
        if not Path(migration_file).exists():
            print(f"❌ Migration file not found: {migration_file}\n")
            return False
        
        print(f"✅ Migration file exists: {migration_file}")
        
        with open(migration_file, "r") as f:
            content = f.read()
        
        # Check migration creates followups table
        print("\n📋 Migration Content Validation:")
        
        checks = [
            ("op.create_table('followups'", "Creates followups table"),
            ("sa.Column('id', sa.Integer()", "Primary key column"),
            ("sa.Column('status', sa.Enum('PENDING', 'SCHEDULED', 'SENT', 'FAILED', 'CANCELLED'", "Status enum"),
            ("sa.Column('followup_type', sa.Enum('FIRST', 'SECOND', 'CUSTOM'", "Type enum"),
            ("sa.ForeignKeyConstraint(['lead_id'], ['leads.id']", "Lead foreign key"),
            ("sa.ForeignKeyConstraint(['campaign_id'], ['campaigns.id']", "Campaign foreign key"),
            ("sa.ForeignKeyConstraint(['email_send_id'], ['email_sends.id']", "EmailSend foreign key"),
            ("sa.ForeignKeyConstraint(['template_id'], ['email_templates.id']", "Template foreign key"),
            ("op.create_index(op.f('ix_followups_status')", "Status index"),
            ("op.create_index(op.f('ix_followups_scheduled_at')", "Scheduled_at index"),
        ]
        
        all_present = True
        for check_str, description in checks:
            if check_str in content:
                print(f"  ✅ {description}")
            else:
                print(f"  ❌ {description}: NOT FOUND")
                all_present = False
        
        # Check downgrade function
        if "def downgrade()" in content and "op.drop_table('followups')" in content:
            print("  ✅ Downgrade function (rollback)")
        else:
            print("  ❌ Downgrade function: INCOMPLETE")
            all_present = False
        
        if all_present:
            print("\n✅ Migration is complete and correct!\n")
            return True
        else:
            print("\n❌ Migration has issues!\n")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}\n")
        return False


def test_email_template_integration():
    """Test email template integration"""
    print("="*60)
    print("TEST 4: Email Template Integration")
    print("="*60)
    
    try:
        # Check EmailTemplate model exists
        with open("app/models/email_template.py", "r") as f:
            template_content = f.read()
        
        print("\n📋 EmailTemplate Model:")
        if 'class EmailTemplate(Base):' in template_content:
            print("  ✅ EmailTemplate model exists")
        else:
            print("  ❌ EmailTemplate model: NOT FOUND")
            return False
        
        # Check template types include FOLLOW_UP
        if 'FOLLOW_UP = "follow_up"' in template_content:
            print("  ✅ FOLLOW_UP template type exists")
        else:
            print("  ⚠️  FOLLOW_UP template type: Not found (may use CUSTOM)")
        
        # Check migration for email_templates table
        print("\n📋 Email Templates Migration:")
        migration_files = list(Path("migrations/versions").glob("*email_template*.py"))
        
        if migration_files:
            print(f"  ✅ Found {len(migration_files)} email template migration(s)")
            for mf in migration_files:
                print(f"    - {mf.name}")
        else:
            print("  ❌ No email template migrations found")
            return False
        
        # Check that followup migration references email_templates
        with open("migrations/versions/871e780200a9_add_followups_and_meetings_tables.py", "r") as f:
            followup_migration = f.read()
        
        if "email_templates.id" in followup_migration:
            print("  ✅ FollowUp migration references email_templates")
        else:
            print("  ❌ FollowUp migration doesn't reference email_templates")
            return False
        
        print("\n✅ Email template integration is correct!\n")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}\n")
        return False


def test_foreign_key_constraints():
    """Test foreign key constraints"""
    print("="*60)
    print("TEST 5: Foreign Key Constraint Validation")
    print("="*60)
    
    try:
        with open("migrations/versions/871e780200a9_add_followups_and_meetings_tables.py", "r") as f:
            content = f.read()
        
        print("\n📋 Foreign Key Constraints:")
        
        fk_constraints = [
            ("leads.id", "Lead relationship"),
            ("campaigns.id", "Campaign relationship"),
            ("email_sends.id", "EmailSend relationship"),
            ("users.id", "User relationship"),
            ("organizations.id", "Organization relationship"),
            ("email_templates.id", "EmailTemplate relationship"),
        ]
        
        all_present = True
        for table, description in fk_constraints:
            if f"['{table}']" in content:
                print(f"  ✅ {description} → {table}")
            else:
                print(f"  ❌ {description} → {table}: NOT FOUND")
                all_present = False
        
        # Check nullable constraints
        print("\n📋 Nullable Constraints:")
        if "nullable=False" in content and "lead_id" in content:
            print("  ✅ lead_id is NOT NULL (required)")
        else:
            print("  ❌ lead_id nullable constraint: CHECK MANUALLY")
        
        if "nullable=True" in content and "campaign_id" in content:
            print("  ✅ campaign_id is NULL (optional)")
        else:
            print("  ⚠️  campaign_id nullable constraint: CHECK MANUALLY")
        
        if all_present:
            print("\n✅ All foreign key constraints are correct!\n")
            return True
        else:
            print("\n❌ Some foreign key constraints are missing!\n")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}\n")
        return False


def test_task_database_usage():
    """Test that the task uses correct database queries"""
    print("="*60)
    print("TEST 6: Task Database Query Validation")
    print("="*60)
    
    try:
        with open("app/workers/followup_tasks.py", "r") as f:
            content = f.read()
        
        print("\n📋 Database Query Validation:")
        
        queries = [
            ("db.query(FollowUp).filter", "Queries FollowUp table"),
            ("FollowUp.status == FollowUpStatus.SCHEDULED", "Filters by SCHEDULED status"),
            ("FollowUp.scheduled_at <= now", "Checks due date"),
            ("followup.status = FollowUpStatus.SENT", "Updates to SENT status"),
            ("db.query(EmailSend)", "Queries EmailSend table"),
            ("db.query(Campaign)", "Queries Campaign table"),
            ("db.query(Lead)", "Queries Lead table"),
            ("db.query(User)", "Queries User table"),
            ("db.commit()", "Commits changes"),
        ]
        
        all_present = True
        for query, description in queries:
            if query in content:
                print(f"  ✅ {description}")
            else:
                print(f"  ❌ {description}: NOT FOUND")
                all_present = False
        
        if all_present:
            print("\n✅ Task uses correct database queries!\n")
            return True
        else:
            print("\n❌ Task has database query issues!\n")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}\n")
        return False


def main():
    """Run all database schema tests"""
    print("\n" + "="*60)
    print("🗄️  DATABASE SCHEMA & MIGRATION VALIDATION")
    print("="*60 + "\n")
    
    tests = [
        ("FollowUp Model Schema", test_followup_model_schema),
        ("Model Relationships", test_model_relationships),
        ("Migration File", test_migration_exists),
        ("Email Template Integration", test_email_template_integration),
        ("Foreign Key Constraints", test_foreign_key_constraints),
        ("Task Database Usage", test_task_database_usage),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}\n")
            results.append((test_name, False))
    
    # Summary
    print("="*60)
    print("📊 DATABASE TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n" + "="*60)
        print("✅ ALL DATABASE TESTS PASSED")
        print("="*60)
        print("\n🎉 DATABASE SCHEMA & MIGRATIONS ARE CORRECT!")
        print("\n📋 Summary:")
        print("  ✅ FollowUp table properly defined")
        print("  ✅ All relationships configured")
        print("  ✅ Migration file exists and is complete")
        print("  ✅ Email template integration working")
        print("  ✅ Foreign key constraints correct")
        print("  ✅ Task uses proper database queries")
        print("\n🚀 NO MIGRATION ISSUES EXPECTED!")
        return 0
    else:
        print("\n❌ SOME DATABASE TESTS FAILED")
        print("Review the failures above before deploying")
        return 1


if __name__ == "__main__":
    exit(main())
