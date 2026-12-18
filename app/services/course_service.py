"""Business logic for Course management with department linkage and safe deletion."""

from app.extensions import db
from app.forms.validators import validate_course_payload
from app.models.course import Course
from app.models.department import Department
from app.services.activity_service import log_activity
from app.services.student_service import ServiceError


def list_courses(department_id: int | None = None) -> list[dict]:
    """Return courses, optionally filtered by department."""
    query = Course.query
    if department_id:
        query = query.filter(Course.department_id == department_id)
    courses = query.order_by(Course.name.asc()).all()
    return [course.to_dict() for course in courses]


def get_course_or_404(course_id: int) -> Course:
    """Fetch course by primary key or raise 404."""
    course = db.session.get(Course, course_id)
    if not course:
        raise ServiceError("Course not found.", status_code=404)
    return course


def create_course(payload: dict, admin_id: int | None = None) -> Course:
    """Validate and create a new course linked to an existing department."""
    cleaned, errors = validate_course_payload(payload)
    if not errors and not db.session.get(Department, cleaned["department_id"]):
        errors["department_id"] = "Selected department does not exist."
    if errors:
        raise ServiceError("Validation failed.", status_code=400, errors=errors)

    if Course.query.filter(Course.code == cleaned["code"]).first():
        raise ServiceError(
            "Course code already exists.",
            status_code=409,
            errors={"code": "This course code is already in use."},
        )
    if Course.query.filter(
        Course.department_id == cleaned["department_id"],
        Course.name.ilike(cleaned["name"]),
    ).first():
        raise ServiceError(
            "A course with this name already exists in the selected department.",
            status_code=409,
            errors={"name": "Course name already exists in this department."},
        )

    course = Course(**cleaned)
    try:
        db.session.add(course)
        db.session.flush()
        log_activity(
            admin_id=admin_id,
            action="CREATE_COURSE",
            entity_type="Course",
            entity_id=course.id,
            description=f"Added course {course.name} ({course.code})",
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return course


def update_course(course_id: int, payload: dict, admin_id: int | None = None) -> Course:
    """Validate and update an existing course."""
    course = get_course_or_404(course_id)
    cleaned, errors = validate_course_payload(payload)
    if not errors and not db.session.get(Department, cleaned["department_id"]):
        errors["department_id"] = "Selected department does not exist."
    if errors:
        raise ServiceError("Validation failed.", status_code=400, errors=errors)

    if Course.query.filter(
        Course.code == cleaned["code"], Course.id != course.id
    ).first():
        raise ServiceError(
            "Course code already exists.",
            status_code=409,
            errors={"code": "This course code is already in use."},
        )
    if Course.query.filter(
        Course.department_id == cleaned["department_id"],
        Course.name.ilike(cleaned["name"]),
        Course.id != course.id,
    ).first():
        raise ServiceError(
            "A course with this name already exists in the selected department.",
            status_code=409,
            errors={"name": "Course name already exists in this department."},
        )

    course.code = cleaned["code"]
    course.name = cleaned["name"]
    course.department_id = cleaned["department_id"]
    course.duration_semesters = cleaned["duration_semesters"]
    course.credits = cleaned["credits"]
    course.description = cleaned["description"]

    try:
        log_activity(
            admin_id=admin_id,
            action="UPDATE_COURSE",
            entity_type="Course",
            entity_id=course.id,
            description=f"Updated course {course.name} ({course.code})",
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return course


def delete_course(course_id: int, admin_id: int | None = None) -> dict:
    """Delete a course only if no students are enrolled in it."""
    course = get_course_or_404(course_id)
    enrolled_count = course.students.count()
    if enrolled_count > 0:
        raise ServiceError(
            f"Cannot delete '{course.name}' because {enrolled_count} student(s) "
            "are currently enrolled in this course.",
            status_code=409,
        )

    summary = {"id": course.id, "code": course.code, "name": course.name}
    try:
        db.session.delete(course)
        log_activity(
            admin_id=admin_id,
            action="DELETE_COURSE",
            entity_type="Course",
            entity_id=summary["id"],
            description=f"Deleted course {summary['name']} ({summary['code']})",
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return summary
