import flet as ft
import pymysql
import hashlib
import fitfinder_app

# ------------------ DB CONFIG (match your fitfinder_api) ------------------
DB_HOST = '192.168.100.253'
DB_NAME = 'fitfinder_db'
DB_USER = 'root'
DB_PASSWORD = 'P@ssword'


def get_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        db=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
        charset='utf8mb4',
    )


def verify_user(identifier: str, password: str):
    if not identifier or not password:
        return None

    hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()

    try:
        conn = get_connection()
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, username, email, full_name, password FROM users WHERE username=%s OR email=%s",
                    (identifier, identifier),
                )
                user = cursor.fetchone()

                if not user:
                    return None

                db_password = user.get('password') or ''
                if db_password == password or db_password == hashed_password:
                    return {
                        'id': user['id'],
                        'username': user['username'],
                        'email': user['email'],
                        'full_name': user.get('full_name'),
                    }
    except Exception as e:
        print('DB Login Error:', e)

    return None


def main(page: ft.Page):
    page.title = 'FitFinder Login'
    page.window_width = 420
    page.window_height = 450
    page.padding = 20

    user_field = ft.TextField(label='Username or Email', width=360)
    password_field = ft.TextField(label='Password', password=True, can_reveal_password=True, width=360)
    msg = ft.Text(value='', color='red')

    def on_login(e):
        msg.value = ''
        page.update()

        user = verify_user(user_field.value.strip(), password_field.value)
        if not user:
            msg.value = 'Login failed: check your username/email and password.'
            msg.color = 'red'
            page.update()
            return

        msg.value = f"Welcome, {user.get('full_name') or user['username']}! Loading FitFinder..."
        msg.color = 'green'
        page.update()

        # เชื่อมไปยังหน้า main app ทันที
        page.controls.clear()
        page.update()
        fitfinder_app.main(page)

    login_button = ft.ElevatedButton('Login', on_click=on_login, width=360)

    page.add(
        ft.Column(
            [
                ft.Text('FitFinder Login', size=24, weight='bold', color='#1e7873'),
                ft.Divider(height=20, color='transparent'),
                user_field,
                password_field,
                login_button,
                msg,
                ft.Text('หมายเหตุ: ระบบเชื่อมต่อตาราง users ในฐานข้อมูล fitfinder_db', size=12, color='grey'),
            ],
            alignment='center',
            horizontal_alignment='center',
            spacing=12,
        )
    )


if __name__ == '__main__':
    # ขึ้นอยู่กับ flet เวอร์ชั่น: หากไม่มี ft.WEB_BROWSER ให้ใช้ ft.app(target=main)
    try:
        ft.app(target=main, view=ft.WEB_BROWSER)
    except AttributeError:
        ft.app(target=main)
