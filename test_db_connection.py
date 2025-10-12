#!/usr/bin/env python3
"""
Test database connection with different password formats
"""
import psycopg2
from urllib.parse import quote_plus

# Your actual password
password = "Oyintando@33"

# Test different connection methods
def test_direct_connection():
    """Test direct connection with psycopg2"""
    print("🔗 Testing direct psycopg2 connection...")
    
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="oyi_db",
            user="postgres",
            password=password
        )
        print("✅ Direct connection successful!")
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Direct connection failed: {e}")
        return False

def test_url_encoded_connection():
    """Test URL encoded connection"""
    print("\n🔗 Testing URL encoded connection...")
    
    # Properly encode the password
    encoded_password = quote_plus(password)
    connection_string = f"postgresql://postgres:{encoded_password}@localhost:5432/oyi_db"
    
    print(f"Connection string: {connection_string}")
    
    try:
        conn = psycopg2.connect(connection_string)
        print("✅ URL encoded connection successful!")
        conn.close()
        return connection_string
    except Exception as e:
        print(f"❌ URL encoded connection failed: {e}")
        return None

def main():
    print("🚀 Testing Database Connection Methods...\n")
    
    # Test direct connection first
    if test_direct_connection():
        # Test URL encoded connection
        connection_string = test_url_encoded_connection()
        if connection_string:
            print(f"\n✅ Use this connection string in your config:")
            print(f"DATABASE_URL={connection_string}")
    
    print("\n🏁 Connection tests completed!")

if __name__ == "__main__":
    main()
