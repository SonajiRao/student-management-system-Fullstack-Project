"""Business logic for Department management with safe deletion guards."""

from app.extensions import db
from app.forms.validators import validate_department_payload
from app.models.department import Department
from app.services.activity_service import log_activity
from app.services.student_service import ServiceError


def list_departments() -> list[dict]:
    """Return all departments ordered by name."""
    departments = Department.query.order_by(Department.name.asc()).all()
    return [dept.to_dict() for dept in departments]


def get_department_or_404(department_id: int) -> Department:
    """Fetch department by primary key or raise 404."""
    department = db.session.get(Department, department_id)
    if not department:
        raise ServiceError("Department not found.", status_code=404)
    return department


def create_department(payload: dict, admin_id: int | None = None) -> Department:
    """Validate and create a new department."""
    cleaned, errors = validate_department_payload(payload)
    if errors:
        raise ServiceError("Validation failed.", status_code=400, errors=errors)

    if Department.query.filter(Department.code == cleaned["code"]).first():
        raise ServiceError(
            "Department code already exists.",
            status_code=409,
            errors={"code": "This department code is already in use."},
        )
    if Department.query.filter(Department.name.ilike(cleaned["name"])).first():
        raise ServiceError(
            "Department name already exists.",
            status_code=409,
            errors={"name": "A department with this name already exists."},
        )

    department = Department(**cleaned)
    try:
        db.session.add(department)
        db.session.flush()
        log_activity(
            admin_id=admin_id,
            action="CREATE_DEPARTMENT",
            entity_type="Department",
            entity_id=department.id,
            description=f"Added department {department.name} ({department.code})",
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return department


def update_department(
    department_id: int, payload: dict, admin_id: int | None = None
) -> Department:
    """Validate and update an existing department."""
    department = get_department_or_404(department_id)
    cleaned, errors = validate_department_payload(payload)
    if errors:
        raise ServiceError("Validation failed.", status_code=400, errors=errors)

    if Department.query.filter(
        Department.code == cleaned["code"], Department.id != department.id
    ).first():
        raise ServiceError(
            "Department code already exists.",
            status_code=409,
            errors={"code": "This department code is already in use."},
        )
    if Department.query.filter(
        Department.name.ilike(cleaned["name"]), Department.id != department.id
    ).first():
        raise ServiceError(
            "Department name already exists.",
            status_code=409,
            errors={"name": "A department with this name already exists."},
        )

    department.code = cleaned["code"]
    department.name = cleaned["name"]
    department.head_of_department = cleaned["head_of_department"]
    department.description = cleaned["description"]

    try:
        log_activity(
            admin_id=admin_id,
            action="UPDATE_DEPARTMENT",
            entity_type="Department",
            entity_id=department.id,
            description=f"Updated department {department.name} ({department.code})",
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return department


def delete_department(department_id: int, admin_id: int | None = None) -> dict:
    """Delete a department only if no students or courses depend on it."""
    department = get_department_or_404(department_id)
    student_count = department.students.count()
    course_count = department.courses.count()

    if student_count > 0:
        raise ServiceError(
            f"Cannot delete '{department.name}' because {student_count} student(s) "
            "are currently enrolled in this department. Reassign or remove them first.",
            status_code=409,
        )
    if course_count > 0:
        raise ServiceError(
            f"Cannot delete '{department.name}' because {course_count} course(s) "
            "are linked to it. Delete or reassign those courses first.",
            status_code=409,
        )

    summary = {"id": department.id, "code": department.code, "name": department.name}
    try:
        db.session.delete(department)
        log_activity(
            admin_id=admin_id,
            action="DELETE_DEPARTMENT",
            entity_type="Department",
            entity_id=summary["id"],
            description=f"Deleted department {summary['name']} ({summary['code']})",
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return summary
