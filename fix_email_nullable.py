"""
Quick fix script to make email column nullable in leads table
Run this on Render Shell or locally to fix the database schema
"""

from app.core.database import engine
from sqlalchemy import text

def fix_email_nullable():
    """Make email column nullable in leads table"""
    
    print("=" * 70)
    print("🔧 FIXING LEADS TABLE - Making email column nullable")
    print("=" * 70)
    
    try:
        with engine.connect() as conn:
            # Start a transaction
            trans = conn.begin()
            
            try:
                # Check current constraint
                print("\n📊 Checking current email column constraint...")
                result = conn.execute(text("""
                    SELECT column_name, is_nullable, data_type
                    FROM information_schema.columns
                    WHERE table_name = 'leads' AND column_name = 'email'
                """))
                
                row = result.fetchone()
                if row:
                    print(f"   Current: {row[0]} | Nullable: {row[1]} | Type: {row[2]}")
                
                # Alter the column to be nullable
                print("\n🔧 Altering email column to allow NULL values...")
                conn.execute(text("ALTER TABLE leads ALTER COLUMN email DROP NOT NULL"))
                
                # Verify the change
                print("\n✅ Verifying the change...")
                result = conn.execute(text("""
                    SELECT column_name, is_nullable, data_type
                    FROM information_schema.columns
                    WHERE table_name = 'leads' AND column_name = 'email'
                """))
                
                row = result.fetchone()
                if row:
                    print(f"   Updated: {row[0]} | Nullable: {row[1]} | Type: {row[2]}")
                
                # Commit the transaction
                trans.commit()
                
                print("\n" + "=" * 70)
                print("✅ SUCCESS! Email column is now nullable")
                print("=" * 70)
                print("\n📝 Leads without emails can now be saved to the database")
                print("   This is essential for Google Maps scraping, as most")
                print("   business listings don't include email addresses.")
                print("\n🚀 You can now re-run the lead generation task!")
                
                return True
                
            except Exception as e:
                trans.rollback()
                print(f"\n❌ Error during migration: {str(e)}")
                return False
                
    except Exception as e:
        print(f"\n❌ Database connection error: {str(e)}")
        return False

if __name__ == "__main__":
    success = fix_email_nullable()
    exit(0 if success else 1)
