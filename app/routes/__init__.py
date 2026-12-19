"""Blueprint registration package."""

from app.routes.auth import auth_bp
from app.routes.courses import courses_bp
from app.routes.dashboard import dashboard_bp
from app.routes.departments import departments_bp
from app.routes.reports import reports_bp
from app.routes.students import students_bp

__all__ = [
    "auth_bp",
    "dashboard_bp",
    "students_bp",
    "departments_bp",
    "courses_bp",
    "reports_bp",
]
