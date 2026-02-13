# 🎓 Student Attendance Management System

![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![JWT](https://img.shields.io/badge/JWT-black?style=for-the-badge&logo=JSON%20web%20tokens)

## 📖 Project Overview

This is a comprehensive **Full-Stack Django Application** designed to manage student attendance efficiently.

Unlike decoupled architectures (e.g., React + Django DRF), this project leverages the power of **Django's Monolithic Architecture**. Both the Backend logic and the Frontend (UI) are handled entirely within Django using **Django Templates (DTL)**. This ensures tightly coupled, secure, and fast server-side rendering.

However, to modernize the application and prepare it for future scalability (such as mobile app integration), I have implemented a **Hybrid Authentication System** involving both standard Sessions and JWT.

---

## 🏗️ Architecture & Design Decisions

### 1. Full-Stack Django (Monolith)
I chose to build the frontend and backend strictly within Django to maximize development speed and security.
* **Backend:** Handles complex ORM queries, role-based access control, and business logic.
* **Frontend:** Uses Django Template Language (DTL) with template inheritance for a modular UI structure.

### 2. Styling (TailwindCSS)
While the structure is standard HTML/Django, the UI is modernized using **TailwindCSS**.
* **Admin & Teacher Panels:** Styled specifically with Tailwind to provide a clean, responsive, and dashboard-style user experience.
* **Student Panel:** Optimized for mobile and desktop viewing.

### 3. Advanced Authentication (Session + JWT)
This is a key feature of the application.
* **Standard Access:** The web interface uses Django's built-in **Session Authentication** for secure, cookie-based login for Admins, Teachers, and Students.
* **API/External Access:** I went a step further by implementing **JWT (JSON Web Tokens)**. Even though the frontend is server-side rendered, the inclusion of JWT allows this system to expose secure API endpoints. This means external systems or a future mobile app can authenticate against this backend without relying on browser cookies.

---

## 📂 Project Structure

The project is organized into modular applications based on user roles and functionality:

```text
student_attendance/          # Project Root
├── manage.py
├── student_attendance/      # Core Project Settings
├── accounts/                # Authentication & Custom User Models
├── admin_panel/             # Logic for Administrator Dashboard
├── teacher_panel/           # Logic for Teacher Dashboard
├── student_panel/           # Logic for Student Dashboard
├── attendance/              # Core Attendance Logic
├── templates/               # Centralized HTML Templates
│   ├── base/                # Base layouts (Navbar, Sidebar, Footer)
│   ├── admin/               # Admin specific views
│   ├── teacher/             # Teacher specific views
│   ├── student/             # Student specific views
│   └── auth/                # Login/Register templates
└── static/                  # CSS (Tailwind), JS, and Images
