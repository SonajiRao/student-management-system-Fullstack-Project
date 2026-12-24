"""Shared pytest fixtures for isolated full-stack testing."""

from datetime import date
import pytest

from app import create_app
from app.extensions import db
from app.models import Admin, Course, Department, Student


@pytest.fixture()
def app():
    """Create a fresh Flask app with an isolated in-memory SQLite database."""
    flask_app = create_app("testing")
    with flask_app.app_context():
        db.create_all()

        admin = Admin(
            username="testadmin",
            email="testadmin@college.edu",
            full_name="Test Administrator",
            role="admin",
        )
        admin.set_password("StrongPass@123")
        db.session.add(admin)

        dept_cs = Department(
            code="CSE",
            name="Computer Science",
            head_of_department="Dr. Turing",
        )
        dept_me = Department(
            code="ME",
            name="Mechanical Engineering",
            head_of_department="Dr. Watt",
        )
        db.session.add_all([dept_cs, dept_me])
        db.session.flush()

        course_cs = Course(
            code="CSE-BE",
            name="B.E. Computer Science",
            department_id=dept_cs.id,
            duration_semesters=8,
            credits=160,
        )
        course_me = Course(
            code="ME-BE",
            name="B.E. Mechanical Engineering",
            department_id=dept_me.id,
            duration_semesters=8,
            credits=160,
        )
        db.session.add_all([course_cs, course_me])
        db.session.flush()

        s1 = Student(
            student_id="STU-2026-0001",
            full_name="Alice Johnson",
            email="alice@campus.edu",
            phone="+91-9876543210",
            gender="Female",
            date_of_birth=date(2005, 5, 15),
            department_id=dept_cs.id,
            course_id=course_cs.id,
            semester=2,
            address="101 Campus Avenue",
            admission_date=date(2025, 8, 1),
            status="Active",
        )
        s2 = Student(
            student_id="STU-2026-0002",
            full_name="Bob Miller",
            email="bob@campus.edu",
            phone="+91-9876543211",
            gender="Male",
            date_of_birth=date(2004, 3, 20),
            department_id=dept_me.id,
            course_id=course_me.id,
            semester=4,
            address="202 Engineering Block",
            admission_date=date(2024, 8, 1),
            status="Inactive",
        )
        db.session.add_all([s1, s2])
        db.session.commit()

    yield flask_app

    with flask_app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """Unauthenticated Flask test client."""
    return app.test_client()


@pytest.fixture()
def auth_client(app):
    """Authenticated Flask test client signed in as testadmin."""
    auth = app.test_client()
    resp = auth.post(
        "/login",
        json={"username": "testadmin", "password": "StrongPass@123"},
    )
    assert resp.status_code == 200
    return auth
