"""
Update sample location URLs with Google Maps links
For the gym place in your database: สานลุมพินี (13.7224, 100.557)
"""

import pymysql

DB_HOST = '192.168.100.253'
DB_NAME = 'fitfinder_db'
DB_USER = 'root'
DB_PASSWORD = 'P@ssword'
TABLE_NAME = 'gym_places'

def update_location_urls():
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            db=DB_NAME,
            charset='utf8mb4'
        )
        cursor = conn.cursor()
        
        print("Updating location URLs with Google Maps links...\n")
        
        # Example: Update location URL for สานลุมพินี
        # Latitude: 13.7224, Longitude: 100.557
        location_id = 1
        location_url = "https://www.google.com/maps?q=13.7224,100.557"
        
        cursor.execute(f"""
            UPDATE {TABLE_NAME}
            SET location_url = %s
            WHERE id = %s
        """, (location_url, location_id))
        conn.commit()
        
        print(f"✓ Updated location ID {location_id}")
        print(f"  URL: {location_url}\n")
        
        # Show all current data
        cursor.execute(f"SELECT id, name, location_url FROM {TABLE_NAME}")
        rows = cursor.fetchall()
        
        print("Updated data in database:")
        print("-" * 70)
        for row in rows:
            print(f"ID: {row[0]} | Name: {row[1]}")
            print(f"URL: {row[2]}\n")
        
        cursor.close()
        conn.close()
        print("✅ Update completed!\n")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    update_location_urls()
