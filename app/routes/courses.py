"""Course management page and API routes."""

from flask import Blueprint, jsonify, render_template, request
from flask_login import current_user, login_required

from app.routes.helpers import get_json_body, handle_api_errors, parse_optional_int
from app.services.course_service import (
    create_course,
    delete_course,
    get_course_or_404,
    list_courses,
    update_course,
)
from app.services.department_service import list_departments

courses_bp = Blueprint("courses", __name__)


@courses_bp.route("/courses")
@login_required
def courses_page():
    """Render course management page."""
    return render_template("courses.html", departments=list_departments())


@courses_bp.route("/api/courses", methods=["GET"])
@login_required
@handle_api_errors
def api_list_courses():
    """List courses, optionally filtered by department_id."""
    department_id = parse_optional_int(request.args.get("department_id"))
    return jsonify({"success": True, "data": list_courses(department_id=department_id)})


@courses_bp.route("/api/courses/<int:course_id>", methods=["GET"])
@login_required
@handle_api_errors
def api_get_course(course_id: int):
    """Get a single course by ID."""
    course = get_course_or_404(course_id)
    return jsonify({"success": True, "data": course.to_dict()})


@courses_bp.route("/api/courses", methods=["POST"])
@login_required
@handle_api_errors
def api_create_course():
    """Create a new course linked to a department."""
    payload = get_json_body()
    course = create_course(payload, admin_id=current_user.id)
    return (
        jsonify(
            {
                "success": True,
                "message": f"Course '{course.name}' added successfully.",
                "data": course.to_dict(),
            }
        ),
        201,
    )


@courses_bp.route("/api/courses/<int:course_id>", methods=["PUT", "PATCH"])
@login_required
@handle_api_errors
def api_update_course(course_id: int):
    """Update an existing course."""
    payload = get_json_body()
    course = update_course(course_id, payload, admin_id=current_user.id)
    return jsonify(
        {
            "success": True,
            "message": f"Course '{course.name}' updated successfully.",
            "data": course.to_dict(),
        }
    )


@courses_bp.route("/api/courses/<int:course_id>", methods=["DELETE"])
@login_required
@handle_api_errors
def api_delete_course(course_id: int):
    """Delete a course if no students are enrolled."""
    summary = delete_course(course_id, admin_id=current_user.id)
    return jsonify(
        {
            "success": True,
            "message": f"Course '{summary['name']}' deleted.",
            "data": summary,
        }
    )
