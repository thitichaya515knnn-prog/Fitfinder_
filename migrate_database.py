"""
Migration script: Replace latitude/longitude with location_url in gym_places table
"""

import pymysql

# Database config
DB_HOST = '192.168.100.253'
DB_NAME = 'fitfinder_db'
DB_USER = 'root'
DB_PASSWORD = 'P@ssword'
TABLE_NAME = 'gym_places'

def migrate():
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            db=DB_NAME,
            charset='utf8mb4'
        )
        cursor = conn.cursor()
        
        print("Starting migration...")
        
        # Step 1: Add location_url column if it doesn't exist
        print("✓ Adding location_url column...")
        cursor.execute(f"""
            ALTER TABLE {TABLE_NAME} 
            ADD COLUMN location_url VARCHAR(500) DEFAULT 'https://maps.google.com'
        """)
        conn.commit()
        
        # Step 2: Drop latitude and longitude columns
        print("✓ Removing latitude column...")
        cursor.execute(f"ALTER TABLE {TABLE_NAME} DROP COLUMN latitude")
        conn.commit()
        
        print("✓ Removing longitude column...")
        cursor.execute(f"ALTER TABLE {TABLE_NAME} DROP COLUMN longitude")
        conn.commit()
        
        print("\n✅ Migration completed successfully!")
        print("Now update the location_url values with actual Google Maps links")
        
        # Show current data
        cursor.execute(f"SELECT id, name, location_url FROM {TABLE_NAME}")
        rows = cursor.fetchall()
        print("\nCurrent data:")
        for row in rows:
            print(f"  ID {row[0]}: {row[1]} -> {row[2]}")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Migration error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    migrate()
