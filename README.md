student_attendance/                  # Project root
│
├── manage.py
│
├── student_attendance/              # Django project folder
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── accounts/                        # User authentication & roles
│   ├── migrations/
│   │   └── __init__.py
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── forms.py
│
├── admin_panel/                     # Admin dashboard
│   ├── migrations/
│   │   └── __init__.py
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── teacher_panel/                   # Teacher dashboard
│   ├── migrations/
│   │   └── __init__.py
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── student_panel/                   # Student dashboard
│   ├── migrations/
│   │   └── __init__.py
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── attendance/                      # Attendance app
│   ├── migrations/
│   │   └── __init__.py
│   ├── __init__.py
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── templates/                        # Centralized templates
│   ├── base/
│   │   ├── admin/
│   │   │   ├── base_admin.html
│   │   │   ├── navbar.html
│   │   │   ├── sidebar.html
│   │   │   └── footer.html
│   │   ├── teacher/
│   │   │   ├── base_teacher.html
│   │   │   ├── navbar.html
│   │   │   ├── sidebar.html
│   │   │   └── footer.html
│   │   └── student/
│   │       ├── base_student.html
│   │       ├── navbar.html
│   │       ├── sidebar.html
│   │       └── footer.html
│   │
│   ├── components/
│   │   ├── alerts.html
│   │   ├── modal.html
│   │   └── pagination.html
│   │
│   ├── auth/
│   │   └── login.html
│   │
│   ├── admin/
│   │   ├── dashboard.html
│   │   ├── teachers.html
│   │   ├── students.html
│   │   ├── classes.html
│   │   └── subjects.html
│   │
│   ├── teacher/
│   │   ├── dashboard.html
│   │   ├── attendance.html
│   │   ├── attendance_history.html
│   │   └── profile.html
│   │
│   └── student/
│       ├── dashboard.html
│       ├── attendance.html
│       ├── profile.html
│       └── reports.html
│
├── static/
│   ├── css/
│   │   └── styles.css
│   ├── js/
│   │   └── scripts.js
│   └── images/
│       └── logo.png
│
└── media/
    └── uploads/
 