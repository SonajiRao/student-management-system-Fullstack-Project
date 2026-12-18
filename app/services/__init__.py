"""Service layer package."""

from app.services.activity_service import log_activity
from app.services.course_service import (
    create_course,
    delete_course,
    get_course_or_404,
    list_courses,
    update_course,
)
from app.services.department_service import (
    create_department,
    delete_department,
    get_department_or_404,
    list_departments,
    update_department,
)
from app.services.report_service import export_students_csv, get_dashboard_statistics
from app.services.student_service import (
    ServiceError,
    create_student,
    delete_student,
    generate_student_id,
    get_student_or_404,
    list_students,
    update_student,
)

__all__ = [
    "ServiceError",
    "log_activity",
    "generate_student_id",
    "list_students",
    "get_student_or_404",
    "create_student",
    "update_student",
    "delete_student",
    "list_departments",
    "get_department_or_404",
    "create_department",
    "update_department",
    "delete_department",
    "list_courses",
    "get_course_or_404",
    "create_course",
    "update_course",
    "delete_course",
    "get_dashboard_statistics",
    "export_students_csv",
]
