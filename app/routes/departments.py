"""Department management page and API routes."""

from flask import Blueprint, jsonify, render_template
from flask_login import current_user, login_required

from app.routes.helpers import get_json_body, handle_api_errors
from app.services.department_service import (
    create_department,
    delete_department,
    get_department_or_404,
    list_departments,
    update_department,
)

departments_bp = Blueprint("departments", __name__)


@departments_bp.route("/departments")
@login_required
def departments_page():
    """Render department management page."""
    return render_template("departments.html")


@departments_bp.route("/api/departments", methods=["GET"])
@login_required
@handle_api_errors
def api_list_departments():
    """List all departments with student and course counts."""
    return jsonify({"success": True, "data": list_departments()})


@departments_bp.route("/api/departments/<int:department_id>", methods=["GET"])
@login_required
@handle_api_errors
def api_get_department(department_id: int):
    """Get a single department by ID."""
    dept = get_department_or_404(department_id)
    return jsonify({"success": True, "data": dept.to_dict()})


@departments_bp.route("/api/departments", methods=["POST"])
@login_required
@handle_api_errors
def api_create_department():
    """Create a new academic department."""
    payload = get_json_body()
    dept = create_department(payload, admin_id=current_user.id)
    return (
        jsonify(
            {
                "success": True,
                "message": f"Department '{dept.name}' added successfully.",
                "data": dept.to_dict(),
            }
        ),
        201,
    )


@departments_bp.route("/api/departments/<int:department_id>", methods=["PUT", "PATCH"])
@login_required
@handle_api_errors
def api_update_department(department_id: int):
    """Update an existing department."""
    payload = get_json_body()
    dept = update_department(department_id, payload, admin_id=current_user.id)
    return jsonify(
        {
            "success": True,
            "message": f"Department '{dept.name}' updated successfully.",
            "data": dept.to_dict(),
        }
    )


@departments_bp.route("/api/departments/<int:department_id>", methods=["DELETE"])
@login_required
@handle_api_errors
def api_delete_department(department_id: int):
    """Delete a department if no students or courses depend on it."""
    summary = delete_department(department_id, admin_id=current_user.id)
    return jsonify(
        {
            "success": True,
            "message": f"Department '{summary['name']}' deleted.",
            "data": summary,
        }
    )
