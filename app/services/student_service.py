"""Business logic and database operations for Student management."""

from datetime import date
from sqlalchemy import or_

from app.extensions import db
from app.forms.validators import validate_student_payload
from app.models.course import Course
from app.models.department import Department
from app.models.student import Student
from app.services.activity_service import log_activity


class ServiceError(Exception):
    """Structured error raised by service layer for clean HTTP mapping."""

    def __init__(self, message: str, status_code: int = 400, errors: dict | None = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.errors = errors or {}


def generate_student_id(admission_date: date | None = None) -> str:
    """Generate a unique readable student ID like STU-2026-0001."""
    year = admission_date.year if admission_date else date.today().year
    prefix = f"STU-{year}-"
    existing = (
        Student.query.filter(Student.student_id.like(f"{prefix}%"))
        .order_by(Student.student_id.desc())
        .all()
    )
    max_seq = 0
    for item in existing:
        tail = item.student_id.replace(prefix, "", 1)
        if tail.isdigit():
            max_seq = max(max_seq, int(tail))
    return f"{prefix}{max_seq + 1:04d}"


def list_students(
    search: str = "",
    department_id: int | None = None,
    course_id: int | None = None,
    semester: int | None = None,
    status: str = "",
    sort_by: str = "created_at",
    sort_order: str = "desc",
    page: int = 1,
    per_page: int = 10,
) -> dict:
    """Query students with backend search, filtering, sorting, and pagination."""
    query = Student.query

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Student.full_name.ilike(term),
                Student.student_id.ilike(term),
                Student.email.ilike(term),
            )
        )

    if department_id:
        query = query.filter(Student.department_id == department_id)
    if course_id:
        query = query.filter(Student.course_id == course_id)
    if semester:
        query = query.filter(Student.semester == semester)
    if status:
        query = query.filter(Student.status == status)

    sort_columns = {
        "full_name": Student.full_name,
        "admission_date": Student.admission_date,
        "student_id": Student.student_id,
        "semester": Student.semester,
        "created_at": Student.created_at,
    }
    sort_col = sort_columns.get(sort_by, Student.created_at)
    if sort_order.lower() == "asc":
        query = query.order_by(sort_col.asc(), Student.id.asc())
    else:
        query = query.order_by(sort_col.desc(), Student.id.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return {
        "items": [student.to_dict() for student in pagination.items],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
        },
    }


def get_student_or_404(student_pk: int) -> Student:
    """Fetch a student by database primary key or raise 404 ServiceError."""
    student = db.session.get(Student, student_pk)
    if not student:
        raise ServiceError("Student record not found.", status_code=404)
    return student


def _verify_department_and_course(department_id: int, course_id: int) -> dict:
    """Ensure department and course exist and course belongs to the department."""
    errors = {}
    department = db.session.get(Department, department_id)
    if not department:
        errors["department_id"] = "Selected department does not exist."

    course = db.session.get(Course, course_id)
    if not course:
        errors["course_id"] = "Selected course does not exist."
    elif department and course.department_id != department.id:
        errors["course_id"] = "Selected course does not belong to the chosen department."
    return errors


def create_student(payload: dict, admin_id: int | None = None) -> Student:
    """Validate, check duplicates, and create a new student record."""
    cleaned, errors = validate_student_payload(payload, is_update=False)
    if not errors:
        errors.update(
            _verify_department_and_course(cleaned["department_id"], cleaned["course_id"])
        )

    if errors:
        raise ServiceError("Validation failed.", status_code=400, errors=errors)

    # Check duplicate email
    if Student.query.filter(Student.email == cleaned["email"]).first():
        raise ServiceError(
            "A student with this email address already exists.",
            status_code=409,
            errors={"email": "This email address is already registered."},
        )

    student_id = cleaned.get("student_id") or generate_student_id(cleaned["admission_date"])
    if Student.query.filter(Student.student_id == student_id).first():
        raise ServiceError(
            "A student with this Student ID already exists.",
            status_code=409,
            errors={"student_id": "This Student ID is already assigned."},
        )

    student = Student(
        student_id=student_id,
        full_name=cleaned["full_name"],
        email=cleaned["email"],
        phone=cleaned["phone"],
        gender=cleaned["gender"],
        date_of_birth=cleaned["date_of_birth"],
        department_id=cleaned["department_id"],
        course_id=cleaned["course_id"],
        semester=cleaned["semester"],
        address=cleaned["address"],
        admission_date=cleaned["admission_date"],
        status=cleaned["status"],
    )

    try:
        db.session.add(student)
        db.session.flush()
        log_activity(
            admin_id=admin_id,
            action="CREATE_STUDENT",
            entity_type="Student",
            entity_id=student.id,
            description=f"Registered student {student.full_name} ({student.student_id})",
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return student


def update_student(student_pk: int, payload: dict, admin_id: int | None = None) -> Student:
    """Validate and update an existing student record."""
    student = get_student_or_404(student_pk)
    cleaned, errors = validate_student_payload(payload, is_update=True)
    if not errors:
        errors.update(
            _verify_department_and_course(cleaned["department_id"], cleaned["course_id"])
        )

    if errors:
        raise ServiceError("Validation failed.", status_code=400, errors=errors)

    # Duplicate email check excluding current student
    existing_email = Student.query.filter(
        Student.email == cleaned["email"], Student.id != student.id
    ).first()
    if existing_email:
        raise ServiceError(
            "Another student is already using this email address.",
            status_code=409,
            errors={"email": "This email address is already registered."},
        )

    if "student_id" in cleaned and cleaned["student_id"] != student.student_id:
        existing_sid = Student.query.filter(
            Student.student_id == cleaned["student_id"], Student.id != student.id
        ).first()
        if existing_sid:
            raise ServiceError(
                "Another student already has this Student ID.",
                status_code=409,
                errors={"student_id": "This Student ID is already assigned."},
            )
        student.student_id = cleaned["student_id"]

    student.full_name = cleaned["full_name"]
    student.email = cleaned["email"]
    student.phone = cleaned["phone"]
    student.gender = cleaned["gender"]
    student.date_of_birth = cleaned["date_of_birth"]
    student.department_id = cleaned["department_id"]
    student.course_id = cleaned["course_id"]
    student.semester = cleaned["semester"]
    student.address = cleaned["address"]
    student.admission_date = cleaned["admission_date"]
    student.status = cleaned["status"]

    try:
        log_activity(
            admin_id=admin_id,
            action="UPDATE_STUDENT",
            entity_type="Student",
            entity_id=student.id,
            description=f"Updated student {student.full_name} ({student.student_id})",
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return student


def delete_student(student_pk: int, admin_id: int | None = None) -> dict:
    """Delete a student record and log the action."""
    student = get_student_or_404(student_pk)
    summary = {"id": student.id, "student_id": student.student_id, "full_name": student.full_name}
    try:
        db.session.delete(student)
        log_activity(
            admin_id=admin_id,
            action="DELETE_STUDENT",
            entity_type="Student",
            entity_id=summary["id"],
            description=f"Deleted student {summary['full_name']} ({summary['student_id']})",
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return summary
