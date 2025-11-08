#!/bin/bash
# Verify scraping results

PROJECT_DIR="/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"
cd "$PROJECT_DIR"

echo "=========================================="
echo "  SCRAPING RESULTS VERIFICATION"
echo "=========================================="
echo ""

source venv/bin/activate

python -c "
from app.core.database import engine
from sqlalchemy import text

print('📊 CHECKING RESULTS...\n')

with engine.connect() as conn:
    # Get all hotel leads from last 10 minutes
    result = conn.execute(text('''
        SELECT 
            company,
            email,
            phone,
            CASE WHEN email IS NOT NULL AND email != '' THEN 'YES' ELSE 'NO' END as has_email,
            CASE WHEN phone IS NOT NULL AND phone != '' THEN 'YES' ELSE 'NO' END as has_phone,
            created_at
        FROM leads 
        WHERE (job_title = 'hotels' OR company LIKE '%hotel%' OR company LIKE '%Hotel%')
        AND created_at >= NOW() - INTERVAL '10 minutes'
        ORDER BY created_at DESC
    '''))
    
    leads = list(result)
    
    if not leads:
        print('❌ NO LEADS FOUND in the last 10 minutes')
        print('   Either scraping hasn\\'t run or there was an error')
        exit(1)
    
    print(f'Found {len(leads)} total leads from last 10 minutes:\n')
    print('=' * 100)
    
    complete_count = 0
    phone_only = 0
    email_only = 0
    
    for i, row in enumerate(leads, 1):
        has_both = row.has_email == 'YES' and row.has_phone == 'YES'
        
        if has_both:
            status = '✅ COMPLETE'
            complete_count += 1
        elif row.has_phone == 'YES':
            status = '📞 Phone only'
            phone_only += 1
        elif row.has_email == 'YES':
            status = '📧 Email only'
            email_only += 1
        else:
            status = '❌ Neither'
        
        company = row.company[:45] if row.company else 'Unknown'
        email_display = row.email[:30] if row.email else '-'
        phone_display = row.phone if row.phone else '-'
        
        print(f'{i:2}. {company:45} | {email_display:30} | {phone_display:15} | {status}')
    
    print('=' * 100)
    print(f'\n📈 SUMMARY:')
    print(f'   ✅ Complete leads (email + phone): {complete_count}')
    print(f'   📞 Phone only: {phone_only}')
    print(f'   📧 Email only: {email_only}')
    print(f'   📊 Total saved: {len(leads)}')
    print()
    
    # Check if we got exactly 5
    if complete_count == 5:
        print('🎉 SUCCESS! Got exactly 5 complete leads as requested!')
        print('   ✅ System stopped at the right point')
        exit(0)
    elif complete_count < 5:
        print(f'⚠️  WARNING: Only got {complete_count} complete leads (expected 5)')
        print('   This might be okay if the target location doesn\\'t have enough businesses with both email and phone')
        exit(0)
    else:
        print(f'❌ ISSUE: Got {complete_count} complete leads (expected exactly 5)')
        print(f'   System should have stopped at 5 but continued to {complete_count}')
        print('   The target_reached flag might not be working correctly')
        exit(1)
"
