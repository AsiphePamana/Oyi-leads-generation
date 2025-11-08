#!/bin/bash

echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║         🔍 VERIFY FACEBOOK SCRAPING RESULTS                          ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""

cd "$(dirname "$0")"
source venv/bin/activate

python3 << 'EOF'
from app.core.database import SessionLocal
from sqlalchemy import text
from datetime import datetime

db = SessionLocal()

print("Checking leads created in last 5 minutes...\n")

results = db.execute(text("""
    SELECT 
        id,
        first_name,
        last_name,
        company,
        email,
        phone,
        source_details,
        linkedin_profile,
        LEFT(notes, 150) as notes_preview,
        created_at
    FROM leads 
    WHERE created_at >= NOW() - INTERVAL '5 minutes'
    ORDER BY created_at DESC
""")).fetchall()

if not results:
    print("❌ No leads created in last 5 minutes")
    print("\nPossible issues:")
    print("  • Task may still be running (check Celery logs)")
    print("  • Task may have failed (check Redis)")
    print("  • No Facebook pages found for your query")
else:
    print(f"✅ Found {len(results)} lead(s):\n")
    print("="*70)
    
    for row in results:
        print(f"\nID: {row[0]}")
        print(f"  Name: {row[1]} {row[2]}")
        print(f"  Company: {row[3] or 'N/A'}")
        print(f"  Email: {row[4] or 'N/A'}")
        print(f"  Phone: {row[5] or 'N/A'}")
        print(f"  Source: {row[6] or 'N/A'}")
        print(f"  FB Profile: {row[7] or 'N/A'}")
        print(f"  Notes: {row[8]}...")
        print(f"  Created: {row[9]}")
        
        # Check if it's Facebook
        is_facebook = (
            row[6] and 'facebook' in str(row[6]).lower()
        ) or (
            row[7] and 'facebook' in str(row[7]).lower()
        ) or (
            row[8] and 'facebook' in str(row[8]).lower()
        )
        
        if is_facebook:
            print("  ✅ FACEBOOK LEAD CONFIRMED!")
        else:
            print("  ⚠️  May not be Facebook (check source)")

db.close()

print("\n" + "="*70)
print("\nTo see full details, run:")
print("  SELECT * FROM leads WHERE id = <lead_id>;")
print("")

EOF
