import flet as ft
import requests

API_BASE_URL = "http://192.168.100.253:3500"


def get_gyms(q=None):
    params = {"q": q} if q else {}
    try:
        r = requests.get(f"{API_BASE_URL}/gyms", params=params, timeout=5)
        r.raise_for_status()
        return r.json() or []
    except Exception as e:
        print('fetch error', e)
        return []


def create_gym(data):
    try:
        r = requests.post(f"{API_BASE_URL}/gyms", json=data, timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print('create error', e)
        return None


def update_gym(gym_id, data):
    try:
        r = requests.put(f"{API_BASE_URL}/gyms/{gym_id}", json=data, timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print('update error', e)
        return None


def main(page: ft.Page):
    page.title = 'FitFinder Edit Manager'
    page.window_resizable = True
    page.padding = 10
    page.bgcolor = '#f4f8fb'

    status_label = ft.Text('', color='red')

    # form fields
    name_field = ft.TextField(label='Name', width=350)
    desc_field = ft.TextField(label='Description', width=350, multiline=True, max_lines=3)
    location_field = ft.TextField(label='Location URL', width=350)
    opening_field = ft.TextField(label='Opening Time (HH:MM)', width=170)
    closing_field = ft.TextField(label='Closing Time (HH:MM)', width=170)
    facilities_field = ft.TextField(label='Facilities', width=350)
    image_field = ft.TextField(label='Image URL', width=350)
    phone_field = ft.TextField(label='Phone', width=350)

    mode = {'action': 'create', 'gym_id': None}

    current_list = ft.Column(spacing=8, scroll='auto', expand=True)

    def load_list(search_term=None):
        current_list.controls.clear()
        gyms = get_gyms(search_term)
        if not gyms:
            current_list.controls.append(ft.Text('No data found', color='grey'))
        for g in gyms:
            item = ft.Container(
                content=ft.Row(
                    [
                        ft.Column([
                            ft.Text(g.get('name', ''), weight='bold'),
                            ft.Text(g.get('description', ''), size=12, color='grey'),
                            ft.Text(f"{g.get('location_url', '')}", size=12, color='#1565c0'),
                        ], spacing=2, expand=True),
                        ft.ElevatedButton('Edit', on_click=lambda e, g=g: edit_item(g)),
                    ],
                    alignment='spaceBetween'
                ),
                padding=10,
                bgcolor='white',
                border_radius=8,
                shadow=ft.BoxShadow(blur_radius=5, color='#18000000')
            )
            current_list.controls.append(item)
        page.update()

    def reset_form():
        mode['action'] = 'create'
        mode['gym_id'] = None
        name_field.value = ''
        desc_field.value = ''
        location_field.value = ''
        opening_field.value = ''
        closing_field.value = ''
        facilities_field.value = ''
        image_field.value = ''
        phone_field.value = ''
        status_label.value = ''
        page.update()

    def edit_item(g):
        mode['action'] = 'edit'
        mode['gym_id'] = g.get('id')
        name_field.value = g.get('name', '')
        desc_field.value = g.get('description', '')
        location_field.value = g.get('location_url', '')
        opening_field.value = g.get('opening_time', '')
        closing_field.value = g.get('closing_time', '')
        facilities_field.value = g.get('facilities', '')
        image_field.value = g.get('image_url', '')
        phone_field.value = g.get('phone', '')
        status_label.value = 'Editing entry ID: ' + str(mode['gym_id'])
        page.update()

    def save_item(e):
        payload = {
            'name': name_field.value.strip(),
            'description': desc_field.value.strip(),
            'location_url': location_field.value.strip(),
            'opening_time': opening_field.value.strip() or '06:00',
            'closing_time': closing_field.value.strip() or '22:00',
            'facilities': facilities_field.value.strip(),
            'image_url': image_field.value.strip(),
            'phone': phone_field.value.strip(),
        }
        if not payload['name']:
            status_label.value = 'Name is required'
            page.update();
            return

        if mode['action'] == 'edit' and mode['gym_id']:
            result = update_gym(mode['gym_id'], payload)
            if result:
                status_label.value = 'Updated successfully'
            else:
                status_label.value = 'Update failed'
        else:
            result = create_gym(payload)
            if result:
                status_label.value = 'Created successfully'
            else:
                status_label.value = 'Create failed'

        reset_form()
        load_list(search_field.value.strip())

    search_field = ft.TextField(
        hint_text='Search..',
        width=380,
        on_change=lambda e: load_list(e.control.value.strip())
    )

    add_button = ft.ElevatedButton('Save', on_click=save_item)
    cancel_button = ft.ElevatedButton('Reset', on_click=lambda e: reset_form())

    page.add(
        ft.Column([
            ft.Text('FitFinder Gym Editor', size=26, weight='bold', color='#1e7873'),
            ft.Row([search_field, ft.ElevatedButton('Reload', on_click=lambda e: load_list(search_field.value.strip()))]),
            status_label,
            current_list,
            ft.Divider(),
            ft.Text('Edit / Add record', weight='bold'),
            name_field,
            desc_field,
            location_field,
            ft.Row([opening_field, closing_field], alignment='spaceBetween'),
            facilities_field,
            image_field,
            phone_field,
            ft.Row([add_button, cancel_button], spacing=10)
        ], spacing=10)
    )

    load_list()


if __name__ == '__main__':
    ft.app(target=main)
