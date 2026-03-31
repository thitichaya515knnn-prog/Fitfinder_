import flet as ft
import requests
import webbrowser

# ======================== CONFIG & COLORS ========================
PRIMARY = "#1e7873"
PRIMARY_DARK = "#155e5a"
ACCENT = "#f39c12"
LIGHTER = "#f8f9fa"

# URL ของ API (ตรวจสอบ Port ให้ตรงกับที่รันใน fitfinder_api.py)
API_BASE_URL = "http://192.168.100.253:3500"

def main(page: ft.Page):
    page.title = "FitFinder - Sports Facility Locator"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = LIGHTER
    page.window_resizable = True
    page.padding = 0
    page.spacing = 0

    def adjust_layout(e=None):
        if page.width and page.width < 640:
            search_input.width = None
            search_input.expand = True
        else:
            search_input.width = 420
            search_input.expand = False
        page.update()

    page.on_resize = adjust_layout

    # ------------------ Search state + API Connection ------------------
    current_search_term = ''

    def fetch_gyms(search_query=None):
        """ดึงข้อมูลจาก API ตามคำค้นหา"""
        try:
            url = f"{API_BASE_URL}/gyms"
            params = {"q": search_query} if search_query else {}
            response = requests.get(url, params=params, timeout=5)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Connection Error: {e}")
            return []

    def on_search_submit(e):
        """ทำงานเมื่อกดปุ่มค้นหา"""
        nonlocal current_search_term
        current_search_term = (search_input.value or '').strip()

        data = fetch_gyms(current_search_term)
        render_list(data)

    # ------------------ Components ------------------
    
    # 1. Header
    header = ft.Container(
        content=ft.Row(
            [
                ft.Text("🏋️ FitFinder", size=22, weight="bold", color=PRIMARY),
                ft.Row([
                    ft.TextButton("❤️"),
                    ft.TextButton("👤"),
                ])
            ],
            alignment="spaceBetween"
        ),
        padding=15,
        bgcolor="white",
        shadow=ft.BoxShadow(blur_radius=10, color="#10000000")
    )

    # 2. Search Bar
    search_input = ft.TextField(
        hint_text="Search parks, stadiums...",
        expand=True,
        border_radius=30,
        content_padding=15,
        border_color="#bdc3c7",
        focused_border_color=PRIMARY,
        on_submit=on_search_submit
    )

    def on_clear_search(e):
        search_input.value = ''
        render_list(fetch_gyms())

    search_bar = ft.Container(
        content=ft.Row([
            search_input,
            ft.Button(
                "🔍",
                on_click=on_search_submit
            )
        ]),
        padding=15,
        bgcolor="white"
    )


    def show_main_view():
        page.controls.clear()
        page.add(
            header,
            search_bar,
            ft.Container(
                content=location_list,
                padding=15,
                expand=True,
                width=page.width - 20 if page.width and page.width > 0 else None,
                bgcolor='transparent'
            )
        )
        page.update()

    def _resolve_image_url(img_url):
        if not img_url:
            return "https://via.placeholder.com/400x200"
        if img_url.startswith("http"):
            return img_url
        return f"{API_BASE_URL}/image/{img_url}"

    # 3. Location Detail (new screen section)
    def show_location_detail(loc):
        # ตรวจสอบ URL รูปภาพ
        img_url = _resolve_image_url(loc.get("image_url"))

        # สร้าง URL สำหรับ Google Maps
        location_url = loc.get("location_url", "")

        async def open_google_maps(e):
            if not location_url:
                print('No location_url in data')
                return
            print('Opening URL:', location_url)
            try:
                await page.launch_url(location_url)
                print('page.launch_url ok')
            except Exception as ex:
                print('page.launch_url failed:', ex)
                try:
                    webbrowser.open(location_url)
                    print('webbrowser.open ok')
                except Exception as ex2:
                    print('webbrowser fallback error:', ex2)

        def go_back(e):
            page.controls.clear()
            page.add(header, search_bar, ft.Container(content=location_list, padding=15, expand=True))
            page.update()

        detail_container = ft.Container(
            expand=True,
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.TextButton('Back', on_click=go_back),
                            ft.Text(loc.get('name', 'รายละเอียด'), weight='bold', size=22)
                        ],
                        alignment='spaceBetween'
                    ),
                    ft.Image(src=img_url, height=220, width=page.width - 40 if page.width and page.width > 0 else None, fit='cover', border_radius=15, expand=True),
                    ft.Text(loc.get('description', 'No description available'), color='grey'),
                    ft.Divider(),
                    ft.Text('🔗 Location URL:', weight='bold', color=PRIMARY),
                    ft.GestureDetector(
                        content=ft.Text(location_url or 'Not set', size=12, color='blue', selectable=True),
                        on_tap=open_google_maps
                    ),
                    ft.Divider(),
                    ft.Text(f'📞 Phone: {loc.get("phone", "N/A")}'),
                    ft.Text(f'🕐 Open Hours: {loc.get("opening_time", "N/A")} - {loc.get("closing_time", "N/A")}'),
                    ft.Text(f'🏗️ Facilities: {loc.get("facilities", "Standard facilities")}'),
                    ft.Row(
                        [
                            ft.Button('📍 Get Directions', bgcolor=PRIMARY, color='white', expand=True, on_click=open_google_maps),
                            ft.Button('❤️ Favorite', expand=True)
                        ],
                        spacing=10
                    )
                ],
                spacing=12,
                scroll='auto',
                expand=True
            ),
            padding=20,
            bgcolor='white',
            border_radius=15,
            shadow=ft.BoxShadow(blur_radius=8, color='#20000000')
        )

        page.controls.clear()
        page.add(detail_container)
        page.update()

    # 4. List Area
    location_list = ft.Column(spacing=15, scroll="auto")

    def render_list(data_list):
        location_list.controls.clear()

        # client-side filter ให้แมตช์คำค้นให้ตรง (ไม่แสดงที่ไม่เกี่ยว)
        term = current_search_term.strip().lower()
        if term:
            filtered = []
            for loc in data_list:
                combined = ' '.join(
                    [
                        str(loc.get('name', '')),
                        str(loc.get('description', '')),
                        str(loc.get('location_url', '')),
                        str(loc.get('phone', '')),
                        str(loc.get('facilities', '')),
                    ]
                ).lower()
                if term in combined:
                    filtered.append(loc)
            data_list = filtered

        if not data_list:
            location_list.controls.append(ft.Text("No results found.", text_align="center", color="grey"))
        else:
            for loc in data_list:
                img_url = loc.get("image_url")
                if img_url and not img_url.startswith("http"):
                    img_url = f"{API_BASE_URL}/image/{img_url}"

                item = ft.Container(
                    content=ft.Column([
                        ft.Image(
                             src=img_url or "https://via.placeholder.com/400x200", 
                            height=200, 
                            width=page.width - 40 if page.width and page.width > 0 else None,
                            fit="cover",  # ใช้ string แทน enum
                            border_radius=15,
                            expand=True
                        ),
                        ft.Container(
                            content=ft.Row([
                                ft.Column([
                                    ft.Text(loc["name"], weight="bold", size=16),
                                    ft.Text(f"📞 {loc.get('phone', 'No phone')}", size=12, color="grey"),
                                ], spacing=2),
                                ft.Text("Open", color=PRIMARY, weight="bold")
                            ], alignment="spaceBetween"),
                            padding=10
                        )
                    ]),
                    bgcolor="white",
                    border_radius=15,
                    on_click=lambda e, l=loc: show_location_detail(l),
                    shadow=ft.BoxShadow(blur_radius=5, color="#20000000")
                )
                location_list.controls.append(item)
        page.update()

    # Layout
    show_main_view()
    adjust_layout()

    # ดึงข้อมูลครั้งแรกเมื่อเปิดแอป
    initial_data = fetch_gyms()
    render_list(initial_data)

# if __name__ == '__main__':
#     ft.run(main)

# ในไฟล์ fitfinder_app.py
if __name__ == '__main__':
    ft.app(target=main)