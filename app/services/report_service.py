"""Dashboard statistics, report aggregations, and CSV export service."""

import csv
import io
from sqlalchemy import func

from app.extensions import db
from app.models.activity_log import ActivityLog
from app.models.course import Course
from app.models.department import Department
from app.models.student import Student


def get_dashboard_statistics() -> dict:
    """Compute live database statistics for dashboard and reports."""
    total_students = Student.query.count()
    active_students = Student.query.filter(Student.status == "Active").count()
    inactive_students = Student.query.filter(Student.status == "Inactive").count()
    graduated_students = Student.query.filter(Student.status == "Graduated").count()
    total_departments = Department.query.count()
    total_courses = Course.query.count()

    # Department distribution using outer join so empty departments are also shown
    dept_rows = (
        db.session.query(
            Department.id,
            Department.code,
            Department.name,
            func.count(Student.id).label("student_count"),
        )
        .outerjoin(Student, Student.department_id == Department.id)
        .group_by(Department.id, Department.code, Department.name)
        .order_by(func.count(Student.id).desc(), Department.name.asc())
        .all()
    )
    department_distribution = [
        {
            "department_id": row.id,
            "code": row.code,
            "name": row.name,
            "count": row.student_count,
        }
        for row in dept_rows
    ]

    # Semester distribution (1..8)
    sem_rows = (
        db.session.query(Student.semester, func.count(Student.id).label("count"))
        .group_by(Student.semester)
        .order_by(Student.semester.asc())
        .all()
    )
    sem_map = {row.semester: row.count for row in sem_rows}
    semester_distribution = [
        {"semester": sem, "label": f"Semester {sem}", "count": sem_map.get(sem, 0)}
        for sem in range(1, 9)
    ]

    # Recent students
    recent_students = [
        student.to_dict()
        for student in Student.query.order_by(Student.created_at.desc(), Student.id.desc())
        .limit(5)
        .all()
    ]

    # Recent activities
    recent_activities = [
        log.to_dict()
        for log in ActivityLog.query.order_by(
            ActivityLog.created_at.desc(), ActivityLog.id.desc()
        )
        .limit(8)
        .all()
    ]

    return {
        "summary": {
            "total_students": total_students,
            "active_students": active_students,
            "inactive_students": inactive_students,
            "graduated_students": graduated_students,
            "total_departments": total_departments,
            "total_courses": total_courses,
        },
        "department_distribution": department_distribution,
        "semester_distribution": semester_distribution,
        "recent_students": recent_students,
        "recent_activities": recent_activities,
    }


def export_students_csv(
    department_id: int | None = None,
    semester: int | None = None,
    status: str = "",
) -> str:
    """Generate CSV text of student records matching optional filters."""
    query = Student.query
    if department_id:
        query = query.filter(Student.department_id == department_id)
    if semester:
        query = query.filter(Student.semester == semester)
    if status:
        query = query.filter(Student.status == status)

    students = query.order_by(Student.student_id.asc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Student ID",
            "Full Name",
            "Email",
            "Phone",
            "Gender",
            "Date of Birth",
            "Department Code",
            "Department Name",
            "Course Code",
            "Course Name",
            "Semester",
            "Address",
            "Admission Date",
            "Status",
        ]
    )

    for s in students:
        writer.writerow(
            [
                s.student_id,
                s.full_name,
                s.email,
                s.phone,
                s.gender,
                s.date_of_birth.isoformat() if s.date_of_birth else "",
                s.department.code if s.department else "",
                s.department.name if s.department else "",
                s.course.code if s.course else "",
                s.course.name if s.course else "",
                s.semester,
                s.address,
                s.admission_date.isoformat() if s.admission_date else "",
                s.status,
            ]
        )

    return output.getvalue()
