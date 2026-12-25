"""Student page routes and RESTful API endpoints for CRUD, search, and filtering."""

from flask import Blueprint, abort, current_app, jsonify, render_template, request
from flask_login import current_user, login_required

from app.extensions import db
from app.models.student import Student
from app.routes.helpers import get_json_body, handle_api_errors, parse_optional_int
from app.services.course_service import list_courses
from app.services.department_service import list_departments
from app.services.student_service import (
    create_student,
    delete_student,
    generate_student_id,
    get_student_or_404,
    list_students,
    update_student,
)

students_bp = Blueprint("students", __name__)


# ---- Page Routes ----


@students_bp.route("/students")
@login_required
def students_page():
    """Render the main student directory page with filter dropdown options."""
    return render_template(
        "students.html",
        departments=list_departments(),
        courses=list_courses(),
    )


@students_bp.route("/students/add")
@login_required
def add_student_page():
    """Render the student registration form page."""
    return render_template(
        "add_student.html",
        departments=list_departments(),
        courses=list_courses(),
    )


@students_bp.route("/students/<int:student_pk>")
@login_required
def student_details_page(student_pk: int):
    """Render individual student profile page."""
    student = db.session.get(Student, student_pk)
    if not student:
        abort(404)
    return render_template("student_details.html", student=student.to_dict())


@students_bp.route("/students/<int:student_pk>/edit")
@login_required
def edit_student_page(student_pk: int):
    """Render the edit form for an existing student."""
    student = db.session.get(Student, student_pk)
    if not student:
        abort(404)
    return render_template(
        "edit_student.html",
        student=student.to_dict(),
        departments=list_departments(),
        courses=list_courses(),
    )


# ---- API Routes ----


@students_bp.route("/api/students", methods=["GET"])
@login_required
@handle_api_errors
def api_list_students():
    """Search, filter, sort, and paginate students."""
    search = request.args.get("q", "").strip()
    department_id = parse_optional_int(request.args.get("department_id"))
    course_id = parse_optional_int(request.args.get("course_id"))
    semester = parse_optional_int(request.args.get("semester"))
    status = request.args.get("status", "").strip()
    sort_by = request.args.get("sort_by", "created_at").strip()
    sort_order = request.args.get("sort_order", "desc").strip()

    page = parse_optional_int(request.args.get("page")) or 1
    default_per_page = current_app.config.get("DEFAULT_PAGE_SIZE", 10)
    max_per_page = current_app.config.get("MAX_PAGE_SIZE", 100)
    per_page = min(
        parse_optional_int(request.args.get("per_page")) or default_per_page,
        max_per_page,
    )

    result = list_students(
        search=search,
        department_id=department_id,
        course_id=course_id,
        semester=semester,
        status=status,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        per_page=per_page,
    )
    return jsonify({"success": True, "data": result})


@students_bp.route("/api/students/next-id", methods=["GET"])
@login_required
def api_next_student_id():
    """Return the next auto-generated Student ID preview."""
    return jsonify({"success": True, "data": {"student_id": generate_student_id()}})


@students_bp.route("/api/students/<int:student_pk>", methods=["GET"])
@login_required
@handle_api_errors
def api_get_student(student_pk: int):
    """Fetch a single student record by primary key."""
    student = get_student_or_404(student_pk)
    return jsonify({"success": True, "data": student.to_dict()})


@students_bp.route("/api/students", methods=["POST"])
@login_required
@handle_api_errors
def api_create_student():
    """Create a new student record."""
    payload = get_json_body()
    student = create_student(payload, admin_id=current_user.id)
    return (
        jsonify(
            {
                "success": True,
                "message": f"Student {student.full_name} ({student.student_id}) registered successfully.",
                "data": student.to_dict(),
            }
        ),
        201,
    )


@students_bp.route("/api/students/<int:student_pk>", methods=["PUT", "PATCH"])
@login_required
@handle_api_errors
def api_update_student(student_pk: int):
    """Update an existing student record."""
    payload = get_json_body()
    student = update_student(student_pk, payload, admin_id=current_user.id)
    return jsonify(
        {
            "success": True,
            "message": f"Student {student.full_name} updated successfully.",
            "data": student.to_dict(),
        }
    )


@students_bp.route("/api/students/<int:student_pk>", methods=["DELETE"])
@login_required
@handle_api_errors
def api_delete_student(student_pk: int):
    """Delete an existing student record."""
    summary = delete_student(student_pk, admin_id=current_user.id)
    return jsonify(
        {
            "success": True,
            "message": f"Student {summary['full_name']} ({summary['student_id']}) deleted.",
            "data": summary,
        }
    )
