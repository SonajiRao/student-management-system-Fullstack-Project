"""Dashboard page and live statistics API endpoints."""

from flask import Blueprint, jsonify, render_template
from flask_login import login_required

from app.services.report_service import get_dashboard_statistics

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def dashboard_page():
    """Render the main administrator dashboard."""
    return render_template("dashboard.html")


@dashboard_bp.route("/api/dashboard/statistics", methods=["GET"])
@login_required
def dashboard_statistics():
    """Return live dashboard statistics computed from the database."""
    stats = get_dashboard_statistics()
    return jsonify({"success": True, "data": stats})
