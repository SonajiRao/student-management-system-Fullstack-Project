"""Reports page, analytics JSON endpoint, and CSV export endpoint."""

from flask import Blueprint, Response, jsonify, render_template, request
from flask_login import current_user, login_required

from app.extensions import db
from app.routes.helpers import parse_optional_int
from app.services.activity_service import log_activity
from app.services.department_service import list_departments
from app.services.report_service import export_students_csv, get_dashboard_statistics

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/reports")
@login_required
def reports_page():
    """Render administrative reports and CSV export page."""
    return render_template("reports.html", departments=list_departments())


@reports_bp.route("/api/reports/students", methods=["GET"])
@login_required
def api_student_report():
    """Return aggregated student report counts."""
    stats = get_dashboard_statistics()
    return jsonify(
        {
            "success": True,
            "data": {
                "summary": stats["summary"],
                "department_distribution": stats["department_distribution"],
                "semester_distribution": stats["semester_distribution"],
            },
        }
    )


@reports_bp.route("/api/reports/students/export", methods=["GET"])
@login_required
def api_export_students_csv():
    """Download student records as a CSV file."""
    department_id = parse_optional_int(request.args.get("department_id"))
    semester = parse_optional_int(request.args.get("semester"))
    status = request.args.get("status", "").strip()

    csv_data = export_students_csv(
        department_id=department_id,
        semester=semester,
        status=status,
    )

    log_activity(
        admin_id=current_user.id,
        action="EXPORT_CSV",
        entity_type="Report",
        description="Exported student records report as CSV",
    )
    db.session.commit()

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=students_report.csv",
            "Cache-Control": "no-store",
        },
    )
