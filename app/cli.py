"""Flask CLI commands and safe database seeding utilities."""

import os
from datetime import date
import click
from flask import current_app
from flask.cli import with_appcontext

from app.extensions import db
from app.models.activity_log import ActivityLog
from app.models.admin import Admin
from app.models.course import Course
from app.models.department import Department
from app.models.student import Student


SAMPLE_DEPARTMENTS = [
    {
        "code": "CSE",
        "name": "Computer Science",
        "head_of_department": "Dr. Arvind Kulkarni",
        "description": "Focuses on algorithms, software systems, AI, and distributed computing.",
    },
    {
        "code": "ISE",
        "name": "Information Science",
        "head_of_department": "Dr. Meera Nair",
        "description": "Covers information architecture, enterprise data, and cloud engineering.",
    },
    {
        "code": "ECE",
        "name": "Electronics and Communication",
        "head_of_department": "Dr. Rajeshwar Rao",
        "description": "Dedicated to embedded systems, VLSI, signal processing, and networking.",
    },
    {
        "code": "ME",
        "name": "Mechanical Engineering",
        "head_of_department": "Dr. Suresh Deshmukh",
        "description": "Covers thermodynamics, robotics, manufacturing, and CAD design.",
    },
    {
        "code": "CE",
        "name": "Civil Engineering",
        "head_of_department": "Dr. Kavita Sharma",
        "description": "Focuses on structural design, smart infrastructure, and sustainability.",
    },
]

SAMPLE_COURSES = [
    ("CSE-BE", "B.E. Computer Science & Engineering", "CSE", 8, 160),
    ("CSE-AI", "B.E. AI & Machine Learning", "CSE", 8, 160),
    ("ISE-BE", "B.E. Information Science & Engineering", "ISE", 8, 160),
    ("ECE-BE", "B.E. Electronics & Communication", "ECE", 8, 160),
    ("ECE-VLSI", "M.Tech. VLSI & Embedded Systems", "ECE", 4, 80),
    ("ME-BE", "B.E. Mechanical Engineering", "ME", 8, 160),
    ("CE-BE", "B.E. Civil Engineering", "CE", 8, 160),
]

SAMPLE_STUDENTS = [
    ("STU-2026-0001", "Aarav Verma", "aarav.verma@campus.edu", "+91-9876501001", "Male", "2006-03-14", "CSE", "CSE-BE", 2, "14 MG Road, Bengaluru", "2025-08-10", "Active"),
    ("STU-2026-0002", "Ananya Iyer", "ananya.iyer@campus.edu", "+91-9876501002", "Female", "2006-07-22", "CSE", "CSE-AI", 2, "28 Indiranagar, Bengaluru", "2025-08-10", "Active"),
    ("STU-2026-0003", "Rohan Deshpande", "rohan.deshpande@campus.edu", "+91-9876501003", "Male", "2005-11-05", "ISE", "ISE-BE", 4, "42 Jayanagar, Bengaluru", "2024-08-12", "Active"),
    ("STU-2026-0004", "Priya Menon", "priya.menon@campus.edu", "+91-9876501004", "Female", "2005-05-18", "ECE", "ECE-BE", 4, "9 Koramangala, Bengaluru", "2024-08-12", "Active"),
    ("STU-2026-0005", "Vikram Singhania", "vikram.singhania@campus.edu", "+91-9876501005", "Male", "2004-09-29", "ME", "ME-BE", 6, "71 Malleshwaram, Bengaluru", "2023-08-14", "Active"),
    ("STU-2026-0006", "Sneha Patil", "sneha.patil@campus.edu", "+91-9876501006", "Female", "2006-01-11", "CE", "CE-BE", 2, "19 Rajajinagar, Bengaluru", "2025-08-11", "Active"),
    ("STU-2026-0007", "Karthik Hegde", "karthik.hegde@campus.edu", "+91-9876501007", "Male", "2004-12-03", "CSE", "CSE-BE", 6, "55 HSR Layout, Bengaluru", "2023-08-14", "Active"),
    ("STU-2026-0008", "Divya Krishnan", "divya.krishnan@campus.edu", "+91-9876501008", "Female", "2005-04-27", "ISE", "ISE-BE", 4, "83 Whitefield, Bengaluru", "2024-08-12", "Inactive"),
    ("STU-2026-0009", "Siddharth Joshi", "siddharth.joshi@campus.edu", "+91-9876501009", "Male", "2003-08-19", "ECE", "ECE-BE", 8, "33 Basavanagudi, Bengaluru", "2022-08-15", "Active"),
    ("STU-2026-0010", "Neha Kulkarni", "neha.kulkarni@campus.edu", "+91-9876501010", "Female", "2006-06-09", "CSE", "CSE-AI", 2, "12 Hebbal, Bengaluru", "2025-08-11", "Active"),
    ("STU-2026-0011", "Aditya Nair", "aditya.nair@campus.edu", "+91-9876501011", "Male", "2004-02-25", "ME", "ME-BE", 6, "64 Yelahanka, Bengaluru", "2023-08-15", "Inactive"),
    ("STU-2026-0012", "Pooja Reddy", "pooja.reddy@campus.edu", "+91-9876501012", "Female", "2003-10-16", "CE", "CE-BE", 8, "21 Banashankari, Bengaluru", "2022-08-16", "Graduated"),
]


def ensure_initial_admin(
    username: str | None = None,
    email: str | None = None,
    full_name: str | None = None,
    password: str | None = None,
) -> tuple[Admin, bool]:
    """Create an initial administrator safely if none exists with the given username/email."""
    username = (username or os.environ.get("ADMIN_USERNAME") or "admin").strip()
    email = (email or os.environ.get("ADMIN_EMAIL") or "admin@college.edu").strip().lower()
    full_name = (full_name or os.environ.get("ADMIN_FULL_NAME") or "System Administrator").strip()
    password = password or os.environ.get("ADMIN_PASSWORD")

    if not password:
        raise ValueError(
            "ADMIN_PASSWORD is not set. Provide it via .env or interactive prompt."
        )

    existing = Admin.query.filter(
        (Admin.username == username) | (Admin.email == email)
    ).first()
    if existing:
        return existing, False

    admin = Admin(username=username, email=email, full_name=full_name, role="admin")
    admin.set_password(password)
    db.session.add(admin)
    db.session.commit()
    return admin, True


def seed_sample_data() -> dict:
    """Insert initial departments, courses, and fictional students without overwriting existing rows."""
    dept_map: dict[str, Department] = {}
    depts_created = 0

    for item in SAMPLE_DEPARTMENTS:
        dept = Department.query.filter_by(code=item["code"]).first()
        if not dept:
            dept = Department(**item)
            db.session.add(dept)
            db.session.flush()
            depts_created += 1
        dept_map[item["code"]] = dept

    course_map: dict[str, Course] = {}
    courses_created = 0
    for code, name, dept_code, duration, credits in SAMPLE_COURSES:
        course = Course.query.filter_by(code=code).first()
        if not course:
            course = Course(
                code=code,
                name=name,
                department_id=dept_map[dept_code].id,
                duration_semesters=duration,
                credits=credits,
                description=f"Academic program for {name}.",
            )
            db.session.add(course)
            db.session.flush()
            courses_created += 1
        course_map[code] = course

    students_created = 0
    for (
        sid,
        full_name,
        email,
        phone,
        gender,
        dob_str,
        dept_code,
        course_code,
        semester,
        address,
        adm_str,
        status,
    ) in SAMPLE_STUDENTS:
        exists = Student.query.filter(
            (Student.student_id == sid) | (Student.email == email)
        ).first()
        if not exists:
            student = Student(
                student_id=sid,
                full_name=full_name,
                email=email,
                phone=phone,
                gender=gender,
                date_of_birth=date.fromisoformat(dob_str),
                department_id=dept_map[dept_code].id,
                course_id=course_map[course_code].id,
                semester=semester,
                address=address,
                admission_date=date.fromisoformat(adm_str),
                status=status,
            )
            db.session.add(student)
            students_created += 1

    if depts_created or courses_created or students_created:
        db.session.add(
            ActivityLog(
                admin_id=None,
                action="SEED_DATA",
                entity_type="System",
                description=(
                    f"Seeded {depts_created} departments, {courses_created} courses, "
                    f"and {students_created} students"
                ),
            )
        )

    db.session.commit()
    return {
        "departments_created": depts_created,
        "courses_created": courses_created,
        "students_created": students_created,
    }


def register_cli_commands(app) -> None:
    """Attach management commands to the Flask CLI."""

    @app.cli.command("init-db")
    @with_appcontext
    def init_db_command():
        """Create all database tables."""
        db.create_all()
        click.echo("Database tables initialized successfully.")

    @app.cli.command("create-admin")
    @click.option("--username", prompt=False, default=None, help="Admin username")
    @click.option("--email", prompt=False, default=None, help="Admin email")
    @click.option("--full-name", prompt=False, default=None, help="Admin full name")
    @click.option("--password", prompt=False, default=None, help="Admin password")
    @with_appcontext
    def create_admin_command(username, email, full_name, password):
        """Safely create an initial administrator account."""
        username = username or os.environ.get("ADMIN_USERNAME") or click.prompt("Username")
        email = email or os.environ.get("ADMIN_EMAIL") or click.prompt("Email")
        full_name = full_name or os.environ.get("ADMIN_FULL_NAME") or click.prompt("Full Name")
        password = password or os.environ.get("ADMIN_PASSWORD") or click.prompt(
            "Password", hide_input=True, confirmation_prompt=True
        )
        admin, created = ensure_initial_admin(username, email, full_name, password)
        if created:
            click.echo(f"Administrator '{admin.username}' created successfully.")
        else:
            click.echo(f"Administrator '{admin.username}' already exists. Skipped.")

    @app.cli.command("seed-db")
    @with_appcontext
    def seed_db_command():
        """Safely seed initial admin (if ADMIN_PASSWORD set) and fictional academic data."""
        db.create_all()
        if os.environ.get("ADMIN_PASSWORD"):
            admin, created = ensure_initial_admin()
            click.echo(
                f"Admin '{admin.username}' {'created' if created else 'already exists'}."
            )
        else:
            click.echo(
                "Skipped automatic admin creation (set ADMIN_PASSWORD or run `flask create-admin`)."
            )
        summary = seed_sample_data()
        click.echo(
            f"Seed complete: +{summary['departments_created']} departments, "
            f"+{summary['courses_created']} courses, +{summary['students_created']} students."
        )

    @app.cli.command("reset-demo")
    @click.confirmation_option(
        prompt="This will delete ALL records in the current database and re-seed demo data. Continue?"
    )
    @with_appcontext
    def reset_demo_command():
        """Reset demonstration data in non-production environments only."""
        if current_app.config.get("ENV") == "production" or not current_app.debug:
            click.echo("Refusing destructive reset outside debug/development mode.")
            return
        db.drop_all()
        db.create_all()
        if os.environ.get("ADMIN_PASSWORD"):
            ensure_initial_admin()
        summary = seed_sample_data()
        click.echo(f"Demo database reset complete: {summary}")
