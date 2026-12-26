# Academic Project Report
## Student Management System – Full Stack Web Application

---

## 1. Abstract

The **Student Management System (SMS) – Full Stack Web Application** is a centralized academic administration portal developed using Python (Flask), SQLAlchemy ORM, SQLite/PostgreSQL, HTML5, CSS3, JavaScript (Fetch API), and Bootstrap 5. Upgraded from a first-semester frontend-only prototype, this system replaces browser-only storage with a secure relational database and RESTful backend APIs. Authorized administrators can authenticate securely, manage departments and courses, register and update student profiles, search and filter records using backend queries, monitor live institutional statistics on a dashboard, and export filtered reports as CSV files. Automated testing using `pytest` verifies authentication, validation, relational delete protection, CRUD persistence, and report generation.

---

## 2. Introduction

Managing student academic records accurately is a core administrative responsibility of any college or engineering institution. In a first-semester frontend-only project, records were confined to a single browser and lacked backend validation or relational structure. In this second-semester engineering project, the application is re-engineered into a true three-tier full-stack architecture consisting of a responsive Bootstrap 5 presentation layer, a modular Flask application layer, and a normalized relational database layer.

---

## 3. Problem Statement

Manual record-keeping using paper registers or disconnected spreadsheets leads to data duplication, formatting errors, lack of centralized search, and difficulty generating department-wise or semester-wise enrollment summaries. Similarly, frontend-only applications using `localStorage` cannot enforce database-level uniqueness, referential integrity between departments and courses, or authenticated access control.

---

## 4. Objectives

1. Upgrade a static frontend Student Management System into a full-stack web application backed by Python Flask and a relational database.
2. Implement secure administrator authentication using password hashing, session cookies, and CSRF protection.
3. Build complete CRUD (Create, Read, Update, Delete) functionality for Students, Departments, and Courses.
4. Enforce both client-side and server-side validation, duplicate prevention, and referential integrity.
5. Provide real-time database-driven dashboard analytics and exportable CSV reports.
6. Verify application reliability through automated `pytest` unit and integration tests.

---

## 5. Existing System

In basic or first-semester prototypes:
- Data resides only in browser memory or `localStorage`, so clearing browser cache erases all records.
- No server-side authentication or password hashing exists.
- Department and course relationships are stored as unvalidated text strings, leading to inconsistent spellings and orphaned records.
- Statistics and reports require manual counting or fragile client-side loops.

---

## 6. Proposed System

The proposed full-stack Student Management System resolves these issues by:
- Storing all records in a normalized relational database (`admins`, `departments`, `courses`, `students`, `activity_logs`).
- Exposing protected RESTful JSON APIs and Jinja2 views organized cleanly into Flask Blueprints (`auth`, `dashboard`, `students`, `departments`, `courses`, `reports`).
- Validating every request on both the browser and the Flask server before committing database transactions.
- Blocking accidental deletion of departments or courses that still contain linked students.
- Providing live KPI cards, distribution breakdowns, and filtered CSV exports directly from SQLAlchemy queries.

---

## 7. Scope

- **In Scope:** Admin login/logout, live dashboard statistics, Student CRUD and profile pages, auto-generated Student IDs, Department and Course CRUD with delete protection, backend search/filter/sort/pagination, audit activity logging, and CSV report export.
- **Out of Scope (Current Version):** Multi-role student/faculty logins, attendance tracking, examination grading, and fee billing.

---

## 8. Hardware Requirements

- **Processor:** Intel Core i3 / AMD Ryzen 3 or higher (64-bit)
- **RAM:** Minimum 4 GB (8 GB recommended for smooth IDE + browser + server execution)
- **Storage:** Minimum 500 MB free disk space for Python environment, source code, and database
- **Display:** 1280×720 or higher resolution (responsive UI also supports mobile viewports)

---

## 9. Software Requirements

- **Operating System:** Windows 10/11, macOS, or Linux
- **Programming Language:** Python 3.10+ (verified on Python 3.13.17)
- **Backend Framework & Libraries:** Flask 3.1.0, Flask-SQLAlchemy 3.1.1, Flask-Login 0.6.3, Flask-WTF 1.2.2, Flask-Migrate 4.1.0, WTForms 3.2.1, email-validator 2.2.0, python-dotenv 1.0.1, Gunicorn 23.0.0
- **Database:** SQLite (local development) / PostgreSQL (production via `psycopg[binary]`)
- **Frontend Technologies:** HTML5, CSS3, JavaScript (ES6 Fetch API), Bootstrap 5.3.3, Bootstrap Icons 1.11.3
- **Development & Testing Tools:** Visual Studio Code, Git, Pytest 8.3.4

---

## 10. System Architecture

The application follows a **Layered Three-Tier Architecture**:
1. **Presentation Layer:** Responsive HTML5/Jinja2 templates styled with Bootstrap 5 and custom CSS (`app/static/css/style.css`). Interactive pages communicate with backend APIs asynchronously via `app/static/js/api.js` using the Fetch API and CSRF headers.
2. **Application & Business Logic Layer:** Flask Blueprints (`app/routes/`) handle HTTP routing and authentication guards (`@login_required`), delegating validation (`app/forms/validators.py`) and database transactions (`app/services/`) cleanly.
3. **Data Persistence Layer:** SQLAlchemy ORM models (`app/models/`) map Python classes to relational database tables, managed with Alembic migrations (`migrations/`).

---

## 11. Database Design

The database consists of five normalized tables:
1. **`admins`**: Stores administrator credentials (`username`, `email`, `full_name`, `password_hash`, `role`, `is_active`, `last_login`).
2. **`departments`**: Stores academic departments (`code`, `name`, `head_of_department`, `description`).
3. **`courses`**: Stores courses linked to a parent department via `department_id` foreign key (`ON DELETE RESTRICT`).
4. **`students`**: Stores student records with unique `student_id` and `email`, linked to `departments.id` and `courses.id` (`ON DELETE RESTRICT`).
5. **`activity_logs`**: Records audit trail entries (`CREATE_STUDENT`, `UPDATE_STUDENT`, `DELETE_STUDENT`, `LOGIN`, `EXPORT_CSV`, etc.) linked optionally to `admins.id` (`ON DELETE SET NULL`).

---

## 12. Module Description

- **Module A — Admin Authentication (`app/routes/auth.py`):** Handles login, password verification via `check_password_hash`, session initialization, logout, and unauthorized access handling (`302` redirect for HTML, `401 JSON` for APIs).
- **Module B — Dashboard (`app/routes/dashboard.py`, `app/services/report_service.py`):** Queries live counts (Total, Active, Inactive, Graduated, Departments, Courses), department/semester breakdowns, 5 latest students, and 8 latest activity logs.
- **Module C & D — Student Management & Registration (`app/routes/students.py`, `app/services/student_service.py`):** Implements auto-generated `STU-YYYY-NNNN` IDs, field validation, duplicate checks, full CRUD, and dynamic department-to-course dropdown filtering.
- **Module E — Department Management (`app/routes/departments.py`):** Manages departments and enforces `409 Conflict` delete protection if students or courses depend on a department.
- **Module F — Course Management (`app/routes/courses.py`):** Manages courses linked to departments and prevents deleting courses with enrolled students.
- **Module G — Student Profile (`app/templates/student_details.html`):** Displays structured personal, contact, and academic details with edit and delete actions.
- **Module H — Search & Filtering (`list_students` in `student_service.py`):** Performs server-side `ILIKE` search, multi-filter queries, sorting, and pagination.
- **Module I — Reports (`app/routes/reports.py`):** Renders summary tables and streams filtered student data as a downloadable CSV file.

---

## 13. Implementation

The codebase is organized using the Flask Application Factory pattern (`create_app()` in `app/__init__.py`) and separated into `models/`, `forms/`, `services/`, `routes/`, `templates/`, and `static/`. SQLite foreign-key enforcement is explicitly enabled on connection (`PRAGMA foreign_keys=ON`). Environment secrets and database URLs are externalized via `.env` and `config.py`.

---

## 14. Testing

Automated tests were written using `pytest` across nine test modules (`tests/test_auth.py`, `tests/test_cli.py`, `tests/test_courses.py`, `tests/test_csrf.py`, `tests/test_dashboard_reports.py`, `tests/test_departments.py`, `tests/test_error_handling.py`, `tests/test_pages.py`, and `tests/test_students.py`) using an isolated in-memory SQLite database (`TestingConfig`), plus a live development smoke check against `instance/sms.db` with `WTF_CSRF_ENABLED=True`:
- Password hashing, email/username login, inactive-admin rejection, and logout session lifecycle verified.
- Unauthorized HTML and API routes verified as blocked (`302` / `401`), plus CSRF token enforcement (`400` without token).
- Student CRUD, duplicate email/ID rejection (`409`), validation errors (`400`), malformed JSON handling, and department-course mismatch rejection verified.
- Backend search, filtering, sorting, and pagination verified.
- Department and course referential delete protection (`409`) verified.
- CLI commands (`init-db`, `create-admin`, `seed-db`), `/health` check, security headers, dashboard statistics updates, and filtered CSV exports verified.
- **Observed Result:** `26 passed` in `pytest -v` and `LIVE_DEV_SMOKE_OK` with 5 departments, 7 courses, and 12 seeded students.

---

## 15. Results

The completed application runs locally via `python run.py`, persists all changes in SQLite (`instance/sms.db`), enforces CSRF and session security, and serves a cohesive institutional UI across desktop and mobile screen sizes.

---

## 16. Advantages

- Reliable persistent storage replacing volatile browser `localStorage`.
- Modular MVC/Service architecture suitable for team collaboration and maintenance.
- Strong data integrity through dual-layer validation and foreign key constraints.
- Automated regression test suite protecting core functionality.

---

## 17. Limitations

- Single administrator role without granular sub-roles (e.g., clerk vs. dean).
- Focused on student, department, and course records rather than attendance or marksheets.
- Ephemeral cloud filesystems require switching `DATABASE_URL` to a managed PostgreSQL database.

---

## 18. Future Enhancements

- Role-based access control for faculty and student self-service logins.
- Attendance, examination gradebook, and fee receipt modules.
- Bulk CSV import and automated email notifications.

---

## 19. Conclusion

This project successfully upgrades a frontend-only Student Management System into a production-structured full-stack web application. Through hands-on implementation of Flask APIs, SQLAlchemy relational modeling, authentication, validation, automated testing, and deployment configuration, the system fulfills all second-semester engineering objectives.

---

## 20. References

1. Flask Official Documentation — https://flask.palletsprojects.com/
2. Flask-SQLAlchemy Documentation — https://flask-sqlalchemy.palletsprojects.com/
3. Flask-Login Documentation — https://flask-login.readthedocs.io/
4. Flask-WTF Documentation — https://flask-wtf.readthedocs.io/
5. Bootstrap 5 Documentation — https://getbootstrap.com/docs/5.3/
6. Pytest Documentation — https://docs.pytest.org/
