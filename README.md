# Student Attendance Register (Flask)

Secure, responsive system with Administrator and Teacher roles. Teachers can take, view, and export attendance to Excel with date & time. Attendance is tracked per **First** and **Second** semester.

## Quick Start

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Login with the default admin:

- Email: **ansantetheophilus055@gmail.com**
- Password: **Futuretech355**

> On first run, the app creates this admin user automatically.

## Features
- Admin: manage teachers, students, courses; assign teachers; enroll students.
- Teacher: take attendance, view, export to Excel (two sheets: First/Second Semester).
- Secure auth (hashed passwords), CSRF protection, role-based access.
- Beautiful Bootstrap UI, responsive for mobile & desktop.

## Notes
- Default DB is SQLite `attendance.db`. Set `DATABASE_URL` env var for MySQL/PostgreSQL.
- Change `SECRET_KEY` in `config.py` for production.
- For production, run via a WSGI server (gunicorn/uwsgi) behind HTTPS and strong session settings.
