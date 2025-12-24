from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from datetime import datetime
import sqlite3
import os
import uvicorn

app = FastAPI(title="Service Booking Admin", version="1.0.0")

os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)
os.makedirs("static/css", exist_ok=True)
os.makedirs("static/js", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def init_db():
    conn = sqlite3.connect('service_booking.db')
    c = conn.cursor()

    c.execute("DROP TABLE IF EXISTS requests")

    c.execute('''
        CREATE TABLE requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT NOT NULL,
            client_phone TEXT NOT NULL,
            service_type TEXT NOT NULL,
            description TEXT,
            scheduled_date TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    test_data = [
        ('Анна Смирнова', '+79991234567', 'маникюр', 'Маникюр с покрытием гель-лак',
         (datetime.now().replace(hour=14, minute=0)).isoformat(), 'confirmed'),
        ('Иван Петров', '+79997654321', 'стрижка', 'Убрать длину',
         (datetime.now().replace(hour=10, minute=0)).isoformat(), 'pending'),
        ('Мария Козлова', '+79998887766', 'макияж', 'Макияж на свадьбу',
         (datetime.now().replace(hour=16, minute=30)).isoformat(), 'completed'),
        ('Сергей Иванов', '+79995554433', 'укладка', 'Укладка волос',
         (datetime.now().replace(hour=9, minute=0)).isoformat(), 'pending'),
        ('Ольга Сидорова', '+79993332211', 'брови', 'Коррекция бровей',
         (datetime.now().replace(hour=11, minute=0)).isoformat(), 'confirmed'),
        ('Елена Волкова', '+79994445566', 'педикюр', 'Педикюр с покрытием',
         (datetime.now().replace(hour=15, minute=0)).isoformat(), 'pending'),
        ('Дмитрий Соколов', '+79997778899', 'стрижка', 'Стрижка по фото',
         (datetime.now().replace(hour=13, minute=30)).isoformat(), 'confirmed'),
    ]

    for data in test_data:
        c.execute('''
            INSERT INTO requests (client_name, client_phone, service_type, 
            description, scheduled_date, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', data)

    conn.commit()
    conn.close()

init_db()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    conn = sqlite3.connect('service_booking.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT * FROM requests")
    requests = [dict(row) for row in c.fetchall()]

    if requests:
        sort_field = None
        for field in ['scheduled_date', 'input_date', 'date', 'created_at']:
            if field in requests[0]:
                sort_field = field
                break

        if sort_field:
            requests.sort(key=lambda x: x[sort_field], reverse=True)

    conn.close()

    status_translation = {
        'pending': 'Ожидает',
        'confirmed': 'Подтверждено',
        'completed': 'Завершено',
        'cancelled': 'Отменено'
    }

    status_colors = {
        'pending': '#b28753',
        'confirmed': '#7b7458',
        'completed': '#507687',
        'cancelled': '#632024'
    }

    service_info = {
        'маникюр': {
            'name': 'Маникюр',
            'color': '#632024'
        },
        'педикюр': {
            'name': 'Педикюр',
            'color': '#b28753'
        },
        'стрижка': {
            'name': 'Стрижка',
            'color': '#507687'
        },
        'брови': {
            'name': 'Коррекция бровей',
            'color': '#7b7458'
        },
        'укладка': {
            'name': 'Укладка волос',
            'color': '#25344f'
        },
        'макияж': {
            'name': 'Макияж',
            'color': '#aaa396'
        }
    }

    date_colors = {
        'today': '#7b7458',
        'tomorrow': '#507687'
    }

    for req in requests:
        service_type = req.get('service_type', '')

        service = service_info.get(service_type, {
            'name': service_type,
            'color': '#2a2a2a'
        })

        req['service_name'] = service['name']
        req['service_color'] = service['color']
        req['service_type_simple'] = service_type

        req['status_ru'] = status_translation.get(req.get('status', 'pending'), req.get('status', 'pending'))

        req['status_color'] = status_colors.get(req.get('status', 'pending'), '#2a2a2a')

        if 'scheduled_date' in req and req['scheduled_date']:
            try:
                date_obj = datetime.fromisoformat(req['scheduled_date'].replace('Z', ''))
                req['formatted_date'] = date_obj.strftime('%d %b %Y')
                req['formatted_time'] = date_obj.strftime('%H:%M')
                req['formatted_datetime'] = date_obj.strftime('%d.%m.%Y %H:%M')
                req['input_date'] = date_obj.strftime('%Y-%m-%dT%H:%M')

                today = datetime.now().date()
                req_date = date_obj.date()
                if req_date == today:
                    req['date_label'] = 'Сегодня'
                    req['date_class'] = 'today'
                    req['date_color'] = date_colors['today']
                elif req_date == today.replace(day=today.day + 1):
                    req['date_label'] = 'Завтра'
                    req['date_class'] = 'tomorrow'
                    req['date_color'] = date_colors['tomorrow']
                else:
                    req['date_label'] = ''
                    req['date_class'] = ''
                    req['date_color'] = '#2a2a2a'

            except Exception as e:
                print(f"Ошибка форматирования даты: {e}")
                req['formatted_date'] = req['scheduled_date']
                req['formatted_time'] = ''
                req['formatted_datetime'] = req['scheduled_date']
                req['input_date'] = ''
                req['date_label'] = ''
                req['date_class'] = ''
                req['date_color'] = '#2a2a2a'

        if 'client_phone' in req:
            phone = req['client_phone']
            if phone.startswith('+7'):
                req['formatted_phone'] = f"+7 ({phone[2:5]}) {phone[5:8]}-{phone[8:10]}-{phone[10:]}"
            else:
                req['formatted_phone'] = phone

    return templates.TemplateResponse("index.html", {
        "request": request,
        "requests": requests,
        "service_info": service_info,
        "now": datetime.now().strftime('%Y-%m-dT%H:%M'),
        "colors": {
            "primary": "#507687",
            "secondary": "#25344f",
            "success": "#7b7458",
            "warning": "#b28753",
            "danger": "#632024",
            "info": "#25344f",
            "light": "#aaa396",
            "dark": "#2a2a2a"
        }
    })


@app.post("/add-request")
async def add_request(
        client_name: str = Form(...),
        client_phone: str = Form(...),
        service_type: str = Form(...),
        description: str = Form(""),
        scheduled_date: str = Form(...)
):
    print(f"\n=== СОЗДАНИЕ ЗАЯВКИ ===")
    print(f"Имя: {client_name}")
    print(f"Телефон: {client_phone}")
    print(f"Услуга: {service_type}")
    print(f"Дата: {scheduled_date}")
    print(f"Описание: {description}")

    allowed_services = ['маникюр', 'педикюр', 'стрижка', 'брови', 'укладка', 'макияж']
    if service_type not in allowed_services:
        print(f"Недопустимая услуга: {service_type}")
        return HTMLResponse(f"""
        <h1>Ошибка</h1>
        <p>Услуга '{service_type}' не поддерживается.</p>
        <p>Разрешенные услуги: {', '.join(allowed_services)}</p>
        <a href="/">Назад</a>
        """)

    try:
        conn = sqlite3.connect('service_booking.db')
        c = conn.cursor()

        c.execute('''
            INSERT INTO requests (client_name, client_phone, service_type, description, scheduled_date)
            VALUES (?, ?, ?, ?, ?)
        ''', (client_name, client_phone, service_type, description, scheduled_date))

        conn.commit()

        c.execute("SELECT COUNT(*) FROM requests")
        count = c.fetchone()[0]
        print(f"Всего записей в БД: {count}")

        conn.close()

        print("Заявка успешно создана!")
        return RedirectResponse(url="/", status_code=303)

    except Exception as e:
        print(f"Ошибка при создании заявки: {e}")
        import traceback
        traceback.print_exc()
        return HTMLResponse(f"""
        <h1>Ошибка при создании заявки</h1>
        <p>{str(e)}</p>
        <a href="/">Вернуться на главную</a>
        """)


@app.post("/reschedule/{request_id}")
async def reschedule_request(request_id: int, new_date: str = Form(...)):
    print(f"\n=== ПЕРЕНАПРАВЛЕНИЕ ЗАЯВКИ ===")
    print(f"ID заявки: {request_id}")
    print(f"Новая дата: {new_date}")

    try:
        conn = sqlite3.connect('service_booking.db')
        c = conn.cursor()

        c.execute("SELECT id, client_name, status, scheduled_date FROM requests WHERE id = ?", (request_id,))
        request = c.fetchone()

        if not request:
            print(f"Заявка с ID {request_id} не найдена!")
            conn.close()
            return HTMLResponse(f"""
            <h1>Ошибка</h1>
            <p>Заявка с ID {request_id} не найдена.</p>
            <a href="/">Вернуться на главную</a>
            """)

        req_id, client_name, status, old_date = request

        if status == 'completed':
            print(f"Заявка {request_id} уже завершена! Нельзя перенести.")
            conn.close()
            return HTMLResponse(f"""
            <h1>Ошибка: Нельзя перенести завершенную заявку</h1>
            <p>Заявка от клиента <strong>{client_name}</strong> уже имеет статус "Завершено".</p>
            <p>Завершенные заявки нельзя переносить.</p>
            <p><strong>Текущая дата:</strong> {old_date}</p>
            <p><strong>Запрошенная новая дата:</strong> {new_date}</p>
            <br>
            <a href="/">Вернуться на главную</a>
            """)

        if status == 'cancelled':
            print(f"Заявка {request_id} отменена! Нельзя перенести.")
            conn.close()
            return HTMLResponse(f"""
            <h1>Ошибка: Нельзя перенести отмененную заявку</h1>
            <p>Заявка от клиента <strong>{client_name}</strong> имеет статус "Отменено".</p>
            <p>Отмененные заявки нельзя переносить.</p>
            <a href="/">Вернуться на главную</a>
            """)

        try:
            new_date_obj = datetime.fromisoformat(new_date.replace('Z', '+00:00'))
            current_date = datetime.now()

            if new_date_obj < current_date:
                print(f"Новая дата в прошлом: {new_date}")
                conn.close()
                return HTMLResponse(f"""
                <h1>Ошибка: Дата в прошлом</h1>
                <p>Нельзя перенести заявку на прошедшую дату.</p>
                <p><strong>Текущее время:</strong> {current_date.strftime('%d.%m.%Y %H:%M')}</p>
                <p><strong>Указанное время:</strong> {new_date_obj.strftime('%d.%m.%Y %H:%M')}</p>
                <a href="/">Вернуться на главную</a>
                """)
        except Exception as e:
            print(f"Ошибка проверки даты: {e}")

        c.execute('UPDATE requests SET scheduled_date = ? WHERE id = ?', (new_date, request_id))
        conn.commit()

        print(f"Заявка {request_id} успешно перенесена с {old_date} на {new_date}")

        conn.close()

    except Exception as e:
        print(f"Ошибка при переносе: {e}")
        import traceback
        traceback.print_exc()
        return HTMLResponse(f"""
        <h1>Ошибка при переносе заявки</h1>
        <p>{str(e)}</p>
        <a href="/">Вернуться на главную</a>
        """)

    return RedirectResponse(url="/", status_code=303)


@app.post("/delete/{request_id}")
async def delete_request(request_id: int):
    print(f"🗑Удаление заявки ID: {request_id}")

    try:
        conn = sqlite3.connect('service_booking.db')
        c = conn.cursor()

        c.execute("SELECT * FROM requests WHERE id = ?", (request_id,))
        request = c.fetchone()

        if request:
            print(f"Найдена заявка для удаления: {request}")
            c.execute('DELETE FROM requests WHERE id = ?', (request_id,))
            conn.commit()
            print(f"Заявка {request_id} удалена успешно!")
        else:
            print(f"Заявка с ID {request_id} не найдена!")

        conn.close()

    except Exception as e:
        print(f"Ошибка при удалении: {e}")
        import traceback
        traceback.print_exc()

    return RedirectResponse(url="/", status_code=303)

if __name__ == "__main__":
    print("Сервис управления заявками запущен!")
    print("Откройте в браузере: http://localhost:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)