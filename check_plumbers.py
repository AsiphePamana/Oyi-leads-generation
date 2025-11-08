#!/usr/bin/env python3
"""Check how many plumber leads have both email and phone"""

from app.core.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    result = conn.execute(text("""
        SELECT 
            company,
            CASE WHEN email IS NOT NULL AND email != '' THEN 'YES' ELSE 'NO' END as has_email,
            CASE WHEN phone IS NOT NULL AND phone != '' THEN 'YES' ELSE 'NO' END as has_phone
        FROM leads 
        WHERE job_title = 'Plumber'
        ORDER BY created_at DESC
        LIMIT 15
    """))
    
    print('Recent Plumber Leads:')
    print('=' * 70)
    both_count = 0
    phone_only = 0
    email_only = 0
    
    for row in result:
        has_both = row.has_email == 'YES' and row.has_phone == 'YES'
        status = '✅ BOTH' if has_both else (
            '📞 Phone only' if row.has_phone == 'YES' else '📧 Email only'
        )
        company_name = row.company[:40] if row.company else 'Unknown'
        print(f'{company_name:40} | Email: {row.has_email:3} | Phone: {row.has_phone:3} | {status}')
        
        if has_both:
            both_count += 1
        elif row.has_phone == 'YES':
            phone_only += 1
        elif row.has_email == 'YES':
            email_only += 1
    
    total = both_count + phone_only + email_only
    print('=' * 70)
    print(f'SUMMARY:')
    print(f'  - Leads with BOTH email + phone: {both_count}')
    print(f'  - Leads with phone only: {phone_only}')
    print(f'  - Leads with email only: {email_only}')
    print(f'  - Total leads saved: {total}')
    print()
    if both_count < 5:
        print(f'⚠️  ISSUE: Only {both_count} leads have BOTH. User requested 5!')
    else:
        print(f'❌ ISSUE: User requested 5 complete leads, but {total} were saved!')
        print(f'   System should have stopped after finding {both_count} with BOTH!')
