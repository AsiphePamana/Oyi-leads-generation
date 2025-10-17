"""
Manual Migration Script
Run this to create all new tables
"""

from sqlalchemy import text
from app.core.database import engine

def run_migration():
    print("🚀 Running manual migration...")
    
    with open('manual_migration.sql', 'r') as f:
        sql = f.read()
    
    # Split by semicolon and execute each statement
    statements = [s.strip() for s in sql.split(';') if s.strip() and not s.strip().startswith('--')]
    
    with engine.connect() as conn:
        for i, statement in enumerate(statements, 1):
            if statement:
                try:
                    print(f"\n[{i}/{len(statements)}] Executing...")
                    result = conn.execute(text(statement))
                    conn.commit()
                    
                    # Try to fetch results for SELECT statements
                    if statement.strip().upper().startswith('SELECT'):
                        rows = result.fetchall()
                        for row in rows:
                            print(f"  ✅ {dict(row)}")
                    else:
                        print(f"  ✅ Success")
                        
                except Exception as e:
                    error_msg = str(e)
                    if 'already exists' in error_msg or 'duplicate' in error_msg.lower():
                        print(f"  ⚠️  Already exists (skipping)")
                    else:
                        print(f"  ❌ Error: {error_msg}")
                        # Continue with other statements
    
    print("\n✅ Migration completed!")
    print("\nRun test_features.py to verify everything works.")

if __name__ == "__main__":
    try:
        run_migration()
    except Exception as e:
        print(f"\n💥 Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
