"""Expose all SQLAlchemy models from a single package."""

from app.models.activity_log import ActivityLog
from app.models.admin import Admin
from app.models.course import Course
from app.models.department import Department
from app.models.student import Student

__all__ = ["Admin", "Department", "Course", "Student", "ActivityLog"]
