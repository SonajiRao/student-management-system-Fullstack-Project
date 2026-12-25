# Student Management System – Full Stack Web Application

A full-stack academic administration portal built with **Python (Flask)**, **SQLAlchemy ORM**, **SQLite / PostgreSQL**, **Bootstrap 5**, and **Vanilla JavaScript (Fetch API)**. Designed as a Second Semester Engineering upgrade from a frontend-only prototype to a secure, database-backed web application.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Objectives](#3-objectives)
4. [Features](#4-features)
5. [Technology Stack](#5-technology-stack)
6. [System Architecture](#6-system-architecture)
7. [Database Design & ER Diagram](#7-database-design--er-diagram)
8. [API Documentation](#8-api-documentation)
9. [Folder Structure](#9-folder-structure)
10. [Installation Instructions (Windows)](#10-installation-instructions-windows)
11. [Environment Configuration](#11-environment-configuration)
12. [Database Initialization & Sample Data](#12-database-initialization--sample-data)
13. [Running the Application](#13-running-the-application)
14. [Testing Instructions](#14-testing-instructions)
15. [Screenshots](#15-screenshots)
16. [Security Considerations](#16-security-considerations)
17. [Limitations](#17-limitations)
18. [Future Enhancements](#18-future-enhancements)
19. [Learning Outcomes](#19-learning-outcomes)
20. [Author & License](#20-author--license)

---

## 1. Project Overview

The **Student Management System (SMS) – Full Stack** provides an institutional portal for authorized college administrators to manage student records, academic departments, courses, enrollment reports, and CSV exports. Unlike frontend-only prototypes that rely on browser `localStorage`, this system uses a Python Flask backend and a relational database as the single source of truth.

## 2. Problem Statement

Educational institutions often struggle with fragmented spreadsheets or static frontend tools that lack persistent storage, server-side validation, relational integrity, and access control. Storing student data solely in a browser cannot support multi-session persistence, duplicate checks, department-course integrity, or secure multi-page reporting.

## 3. Objectives

- Build a clean 3-tier full-stack web application (Frontend UI, Flask REST/Page Backend, Relational Database).
- Enforce secure administrator authentication, password hashing, CSRF protection, and session management.
- Implement full CRUD operations for Students, Departments, and Courses with relational constraints.
- Provide backend-powered search, multi-criteria filtering, sorting, and pagination.
- Compute real-time dashboard statistics and exportable CSV reports directly from database queries.

## 4. Features

- **Admin Authentication:** Secure sign-in/sign-out (`Flask-Login`), `Werkzeug` password hashing, CSRF tokens, and protected HTML/API routes.
- **Live Dashboard:** Total, active, inactive, and graduated student counts; department and semester distributions; recent registrations; and an audit `ActivityLog` feed.
- **Student Management (CRUD):** Auto-generated unique Student IDs (`STU-YYYY-NNNN`), full registration form, profile view, inline edit, and confirmation-modal delete.
- **Dual-Layer Validation:** Client-side JavaScript checks paired with strict server-side validation and duplicate email/Student ID prevention.
- **Department & Course Management:** Full CRUD with referential delete protection (blocks deleting departments with students/courses or courses with enrolled students).
- **Search, Filter, Sort & Pagination:** Backend SQLAlchemy queries by name, Student ID, email, department, course, semester, and status.
- **Reports & CSV Export:** Department-wise and semester-wise enrollment summaries with filtered CSV download.
- **Responsive Institutional UI:** Navy blue, white, and light grey Bootstrap 5 dashboard layout with mobile sidebar navigation.

## 5. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | HTML5, CSS3, JavaScript (ES6 Fetch API), Bootstrap 5.3, Bootstrap Icons |
| **Backend** | Python 3.13, Flask 3.1, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Flask-Migrate |
| **Database** | SQLite (local development), PostgreSQL (production-ready via `DATABASE_URL`) |
| **Testing** | Pytest |
| **Production Server** | Gunicorn |

## 6. System Architecture

```mermaid
flowchart LR
    Browser["Browser UI (HTML5 / Bootstrap 5 / Fetch API)"]
    Flask["Flask App Factory & Blueprints"]
    Auth["Flask-Login + CSRFProtect"]
    Services["Service Layer & Validators"]
    ORM["SQLAlchemy ORM + Alembic Migrations"]
    DB[("SQLite / PostgreSQL Database")]

    Browser -->|"HTTP / JSON + X-CSRFToken"| Flask
    Flask --> Auth
    Auth --> Services
    Services --> ORM
    ORM --> DB
```

## 7. Database Design & ER Diagram

```mermaid
erDiagram
    ADMINS ||--o{ ACTIVITY_LOGS : "records"
    DEPARTMENTS ||--o{ COURSES : "offers"
    DEPARTMENTS ||--o{ STUDENTS : "enrolls"
    COURSES ||--o{ STUDENTS : "contains"

    ADMINS {
        int id PK
        string username UK
        string email UK
        string full_name
        string password_hash
        string role
        boolean is_active
        datetime created_at
        datetime last_login
    }

    DEPARTMENTS {
        int id PK
        string code UK
        string name UK
        string head_of_department
        text description
        datetime created_at
    }

    COURSES {
        int id PK
        string code UK
        string name
        int department_id FK
        int duration_semesters
        int credits
        text description
        datetime created_at
    }

    STUDENTS {
        int id PK
        string student_id UK
        string full_name
        string email UK
        string phone
        string gender
        date date_of_birth
        int department_id FK
        int course_id FK
        int semester
        text address
        date admission_date
        string status
        datetime created_at
        datetime updated_at
    }

    ACTIVITY_LOGS {
        int id PK
        int admin_id FK
        string action
        string entity_type
        int entity_id
        string description
        datetime created_at
    }
```

## 8. API Documentation

All `/api/*` endpoints require an authenticated admin session (`401 Unauthorized` if not signed in). Mutating requests (`POST`, `PUT`, `DELETE`) require the `X-CSRFToken` header in browser sessions.

| Module | Method | Endpoint | Purpose |
| :--- | :--- | :--- | :--- |
| **Auth** | `POST` | `/login` | Authenticate administrator credentials |
| **Auth** | `POST` | `/logout` | Sign out and clear session |
| **Auth** | `GET` | `/api/auth/me` | Get current signed-in admin info |
| **Dashboard** | `GET` | `/api/dashboard/statistics` | Fetch live KPI counts, distributions, recent students & logs |
| **Students** | `GET` | `/api/students` | List students (`q`, `department_id`, `course_id`, `semester`, `status`, `sort_by`, `sort_order`, `page`, `per_page`) |
| **Students** | `GET` | `/api/students/<id>` | Get a single student record |
| **Students** | `POST` | `/api/students` | Register a new student (`201 Created`) |
| **Students** | `PUT` | `/api/students/<id>` | Update student details |
| **Students** | `DELETE` | `/api/students/<id>` | Delete student record |
| **Departments** | `GET` | `/api/departments` | List all departments with counts |
| **Departments** | `POST` | `/api/departments` | Add a new department |
| **Departments** | `PUT` | `/api/departments/<id>` | Update department details |
| **Departments** | `DELETE` | `/api/departments/<id>` | Delete empty department (`409` if linked students/courses exist) |
| **Courses** | `GET` | `/api/courses` | List courses (optional `?department_id=`) |
| **Courses** | `POST` | `/api/courses` | Add a new course |
| **Courses** | `PUT` | `/api/courses/<id>` | Update course details |
| **Courses** | `DELETE` | `/api/courses/<id>` | Delete course (`409` if students enrolled) |
| **Reports** | `GET` | `/api/reports/students` | Get summary enrollment report JSON |
| **Reports** | `GET` | `/api/reports/students/export` | Download filtered CSV student report |

## 9. Folder Structure

```text
student-management-system-fullstack/
├── app/
│   ├── __init__.py             # Application factory, error handlers, SQLite FK pragma
│   ├── extensions.py           # SQLAlchemy, LoginManager, CSRFProtect, Migrate
│   ├── cli.py                  # CLI commands (init-db, create-admin, seed-db, reset-demo)
│   ├── forms/                  # LoginForm and server-side payload validators
│   ├── models/                 # Admin, Department, Course, Student, ActivityLog
│   ├── routes/                 # Modular Flask Blueprints (HTML + JSON APIs)
│   ├── services/               # Business logic, transactions, CSV generation
│   ├── templates/              # Jinja2 Bootstrap 5 templates + error pages
│   └── static/                 # Custom CSS and modular Fetch API JavaScript
├── docs/                       # Academic Report, 25 Viva Q&A, Deployment Guide
├── migrations/                 # Alembic database migration scripts
├── tests/                      # Pytest automated test suite
├── instance/                   # Local SQLite database (ignored by Git)
├── config.py                   # Development, Testing, Production configs
├── run.py                      # Application entrypoint
├── seed.py                     # Safe database initialization & sample data script
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Pytest configuration
├── .env.example                # Environment variable template
├── .gitignore                  # Ignored files (venv, .env, instance/*.db)
└── LICENSE                     # MIT License
```

## 10. Installation Instructions (Windows)

```powershell
# 1. Clone the repository and enter the folder
git clone <your-repo-url>
cd student-management-system-fullstack

# 2. Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt
```

## 11. Environment Configuration

Copy `.env.example` to `.env` and update the placeholder values:

```powershell
Copy-Item .env.example .env
```

Never commit `.env` or real passwords to GitHub.

## 12. Database Initialization & Sample Data

```powershell
$env:FLASK_APP="run.py"

# Apply schema migrations
flask db upgrade

# Create initial admin and seed 5 departments, 7 courses, and 12 fictional students
python seed.py
```

Or create an admin interactively without storing a password in `.env`:

```powershell
flask create-admin
```

## 13. Running the Application

```powershell
python run.py
```

Open `http://127.0.0.1:5000` in your browser and sign in with the administrator credentials configured during setup.

## 14. Testing Instructions

```powershell
pytest -v
```

Tests run against an isolated in-memory SQLite database (`TestingConfig`) so your local development database is untouched.

## 15. Screenshots

Add captured UI screenshots inside the `screenshots/` directory (`login.png`, `dashboard.png`, `students.png`, `student_profile.png`) and link them here before final submission.

## 16. Security Considerations

- Passwords are hashed using `werkzeug.security.generate_password_hash` (PBKDF2/scrypt) and never stored in plaintext.
- Forms and JSON API mutations are protected by Flask-WTF `CSRFProtect`.
- Session cookies enable `HttpOnly` and `SameSite=Lax`, with `Secure=True` configurable for HTTPS production.
- All administrative pages and API endpoints enforce `@login_required`.
- SQLAlchemy ORM uses parameterized queries to prevent SQL injection.

## 17. Limitations

- Supports single-role (`admin`) access rather than separate student/faculty self-service portals.
- Does not yet include attendance tracking, exam marks, or fee management.
- Local SQLite storage is not suitable for ephemeral cloud containers (PostgreSQL is recommended for cloud deployment).

## 18. Future Enhancements

- Role-based access control (Faculty and Student login portals).
- Attendance, timetable, and gradebook modules.
- Automated email notifications on student registration.
- Bulk CSV student import alongside CSV export.

## 19. Learning Outcomes

- Designing normalized relational schemas with primary keys, foreign keys, and delete constraints.
- Building modular Flask backends with Blueprints, services, and server-side validation.
- Integrating HTML/Bootstrap interfaces with backend APIs using JavaScript `fetch()`.
- Writing automated integration tests with `pytest` and preparing apps for GitHub and cloud deployment.

## 20. Author & License

- **Project:** Second Semester Engineering Academic Project
- **License:** Released under the [MIT License](LICENSE).
