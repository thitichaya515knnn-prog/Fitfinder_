from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Optional, List
import pymysql

# ---------------- DATABASE CONFIG ----------------
DB_HOST = '192.168.100.253'
DB_NAME = 'fitfinder_db'
DB_USER = 'root'
DB_PASSWORD = 'P@ssword'  # ปรับให้ตรงกับรหัสผ่านจริงของคุณ
TABLE_NAME = 'gym_places'

# ---------------- MODELS ----------------
class GymPlaceBase(BaseModel):
    name: str
    description: Optional[str] = None
    location_url: str
    opening_time: Optional[str] = Field(default='06:00')
    closing_time: Optional[str] = Field(default='22:00')
    facilities: Optional[str] = None
    image_url: Optional[str] = None
    phone: Optional[str] = None

class GymPlace(GymPlaceBase):
    id: int

app = FastAPI(title='FitFinder Book-style API')
app.mount('/image', StaticFiles(directory='image'), name='image')

# ---------------- DATABASE CONNECTION ----------------
def get_connection():
    # ปรับให้เข้ากับ pymysql เวอร์ชันใหม่ที่ `auth_plugin` ถูกยกเลิก
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        db=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
        charset='utf8mb4'
    )

# ---------------- SAFE QUERY ----------------
def safe_query(query, params=None, fetchone=False):
    try:
        conn = get_connection()
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                return cursor.fetchone() if fetchone else cursor.fetchall()
    except Exception as e:
        print('❌ DB ERROR:', e)
        return None

# ---------------- HEALTH CHECK ----------------
@app.get('/api/health')
def health_check():
    row = safe_query('SELECT 1 AS status', fetchone=True)
    if not row:
        raise HTTPException(status_code=500, detail='Database connection failed')
    return {'status': 'ok', 'detail': 'fitfinder_db reachable'}

# ---------------- GET ALL GYMS ----------------
@app.get('/gyms', response_model=List[GymPlace])
def get_gyms(q: Optional[str] = None, limit: int = 100, offset: int = 0):
    query = f"SELECT id, name, description, location_url, opening_time, closing_time, facilities, image_url, phone FROM {TABLE_NAME}"
    params = []
    if q:
        query += (' WHERE name LIKE %s OR description LIKE %s OR location_url LIKE %s '
                  'OR phone LIKE %s OR facilities LIKE %s')
        wildcard = f'%{q}%'
        params.extend([wildcard, wildcard, wildcard, wildcard, wildcard])
    query += ' ORDER BY id ASC LIMIT %s OFFSET %s'
    params.extend([limit, offset])

    rows = safe_query(query, tuple(params))
    return rows or []


# ---------------- GET GYM BY ID ----------------
@app.get('/gyms/{gym_id}', response_model=GymPlace)
def get_gym_by_id(gym_id: int):
    row = safe_query(
        f"SELECT id, name, description, location_url, opening_time, closing_time, facilities, image_url, phone FROM {TABLE_NAME} WHERE id=%s",
        (gym_id,),
        fetchone=True
    )
    if not row:
        raise HTTPException(status_code=404, detail='Gym place not found')
    return row

# ---------------- ADD GYM ----------------
@app.post('/gyms', response_model=GymPlace)
def add_gym(gym: GymPlaceBase):
    try:
        conn = get_connection()
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"""
                    INSERT INTO {TABLE_NAME} (name, description, location_url, opening_time, closing_time, facilities, image_url, phone)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                    """,
                    (
                        gym.name,
                        gym.description,
                        gym.location_url,
                        gym.opening_time,
                        gym.closing_time,
                        gym.facilities,
                        gym.image_url,
                        gym.phone,
                    ),
                )
                new_id = cursor.lastrowid
                return get_gym_by_id(new_id)
    except Exception as e:
        print('ADD ERROR:', e)
        raise HTTPException(status_code=500, detail='Insert failed')

# ---------------- UPDATE GYM ----------------
@app.put('/gyms/{gym_id}', response_model=GymPlace)
def update_gym(gym_id: int, gym: GymPlaceBase):
    try:
        conn = get_connection()
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"""
                    UPDATE {TABLE_NAME}
                    SET name=%s,
                        description=%s,
                        location_url=%s,
                        opening_time=%s,
                        closing_time=%s,
                        facilities=%s,
                        image_url=%s,
                        phone=%s
                    WHERE id=%s
                    """,
                    (
                        gym.name,
                        gym.description,
                        gym.location_url,
                        gym.opening_time,
                        gym.closing_time,
                        gym.facilities,
                        gym.image_url,
                        gym.phone,
                        gym_id,
                    ),
                )
                if cursor.rowcount == 0:
                    raise HTTPException(status_code=404, detail='Gym place not found')
                return get_gym_by_id(gym_id)
    except HTTPException:
        raise
    except Exception as e:
        print('UPDATE ERROR:', e)
        raise HTTPException(status_code=500, detail='Update failed')

# ---------------- DELETE GYM ----------------
@app.delete('/gyms/{gym_id}', response_model=GymPlace)
def delete_gym(gym_id: int):
    row = get_gym_by_id(gym_id)
    try:
        conn = get_connection()
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(f"DELETE FROM {TABLE_NAME} WHERE id=%s", (gym_id,))
                if cursor.rowcount == 0:
                    raise HTTPException(status_code=404, detail='Gym place not found')
                return row
    except HTTPException:
        raise
    except Exception as e:
        print('DELETE ERROR:', e)
        raise HTTPException(status_code=500, detail='Delete failed')

# ---------------- RUN SERVER ----------------
if __name__ == '__main__':
    import uvicorn
    # เปลี่ยนจาก 'fitfinder_book_api:app' เป็น 'fitfinder_api:app' (ตามชื่อไฟล์ของคุณ)
    uvicorn.run('fitfinder_api:app', host='0.0.0.0', port=8002, reload=True)