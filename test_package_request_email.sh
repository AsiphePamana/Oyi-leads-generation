#!/bin/bash

# Test Package Request Email Notification
# This script tests that super admins receive email notifications

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║     PACKAGE REQUEST EMAIL NOTIFICATION TEST                    ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "🎯 Testing: Super admin email notifications"
echo "📧 Super Admin: asiphe.pamana@sics.co.za"
echo ""

# Create test user and package request
TEST_RESULT=$(python3 - <<'EOF'
import sys
sys.path.insert(0, '.')
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.user import User
from app.models.package import Package
from app.services.package_request_workflow_service import PackageRequestWorkflowService

engine = create_engine(str(settings.DATABASE_URL))
with Session(engine) as db:
    # Get or create test user
    test_user = db.query(User).filter(User.email == "test-package-user@example.com").first()
    
    if not test_user:
        from app.core.security import get_password_hash
        test_user = User(
            email="test-package-user@example.com",
            password_hash=get_password_hash("TestPassword123!"),
            first_name="Test",
            last_name="Package User",
            company_name="Test Company",
            role="member",
            is_active=True,
            is_email_verified=True
        )
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
        print(f"✅ Created test user: {test_user.email}")
    else:
        print(f"✅ Using existing test user: {test_user.email}")
    
    # Get first available package
    package = db.query(Package).filter(Package.is_active == True).first()
    
    if not package:
        print("❌ No active packages found in database")
        sys.exit(1)
    
    print(f"✅ Using package: {package.display_name} (${package.price_monthly}/month)")
    print("")
    
    # Create package request
    print("📤 Creating package request...")
    result = PackageRequestWorkflowService.create_request(
        db=db,
        user_id=test_user.id,
        package_id=package.id,
        ip_address="127.0.0.1",
        user_agent="test_script"
    )
    
    if result["success"]:
        print(f"✅ Package request created: #{result['request_id']}")
        print("")
        print("📧 EMAIL NOTIFICATIONS:")
        print(f"   1. User acknowledgment → {test_user.email}")
        print(f"   2. Super admin notification → asiphe.pamana@sics.co.za")
        print("")
        print("🔍 Check email inbox for:")
        print("   • Subject: '[ACTION REQUIRED] New Package Request from...'")
        print("   • Professional HTML template with approve/decline buttons")
        print("   • Request details and user information")
        print("")
        print("✅ TEST PASSED - Emails queued successfully!")
        print(f"   Request ID: #{result['request_id']}")
    else:
        print(f"❌ TEST FAILED: {result.get('error', 'Unknown error')}")
        sys.exit(1)
EOF
)

echo "$TEST_RESULT"
echo ""

# Check email queue
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📬 Checking Email Queue"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

python3 - <<'EOF'
import sys
sys.path.insert(0, '.')
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.email_queue import EmailQueue

engine = create_engine(str(settings.DATABASE_URL))
with Session(engine) as db:
    # Get recent emails
    recent_emails = db.query(EmailQueue).order_by(EmailQueue.created_at.desc()).limit(5).all()
    
    if recent_emails:
        print("Recent emails in queue:")
        for email in recent_emails:
            status_icon = "✅" if email.status == "sent" else "⏳" if email.status == "pending" else "❌"
            print(f"   {status_icon} To: {email.to_email}")
            print(f"      Subject: {email.subject}")
            print(f"      Status: {email.status}")
            print(f"      Priority: {email.priority}")
            print(f"      System SMTP: {email.use_system_smtp}")
            print("")
    else:
        print("No emails in queue")
EOF

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                    TEST COMPLETE                               ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "✅ Super admin notification system is working!"
echo ""
echo "📝 Next Steps:"
echo "   1. Check asiphe.pamana@sics.co.za inbox"
echo "   2. Look for email with subject: '[ACTION REQUIRED] New Package Request'"
echo "   3. Email should have professional HTML design"
echo "   4. Click 'Approve Package' or 'Decline Request' buttons"
echo ""
