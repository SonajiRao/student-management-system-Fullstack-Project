"""Authentication routes for administrator login, logout, and session check."""

from datetime import datetime, timezone
from urllib.parse import urlparse
from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.extensions import db
from app.forms.validators import LoginForm
from app.models.admin import Admin
from app.services.activity_service import log_activity

auth_bp = Blueprint("auth", __name__)


def _is_safe_next_url(target: str | None) -> bool:
    """Prevent open redirects by allowing only local relative paths."""
    if not target:
        return False
    parsed = urlparse(target)
    return not parsed.netloc and not parsed.scheme and target.startswith("/")


@auth_bp.route("/")
def index():
    """Root entrypoint redirecting authenticated admins to dashboard, others to login."""
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.dashboard_page"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Render login page and authenticate administrator credentials."""
    if current_user.is_authenticated:
        if request.is_json:
            return jsonify({"success": True, "admin": current_user.to_dict()})
        return redirect(url_for("dashboard.dashboard_page"))

    form = LoginForm()

    if request.method == "POST":
        if request.is_json:
            payload = request.get_json(silent=True) or {}
            identifier = str(payload.get("username", "")).strip()
            password = str(payload.get("password", ""))
            remember = bool(payload.get("remember", False))
        else:
            if not form.validate_on_submit():
                flash("Please fill in both username and password.", "danger")
                return render_template("login.html", form=form), 400
            identifier = form.username.data.strip()
            password = form.password.data
            remember = bool(form.remember.data)

        if not identifier or not password:
            if request.is_json:
                return (
                    jsonify(
                        {
                            "success": False,
                            "message": "Username/email and password are required.",
                        }
                    ),
                    400,
                )
            flash("Username/email and password are required.", "danger")
            return render_template("login.html", form=form), 400

        admin = Admin.query.filter(
            (Admin.username == identifier) | (Admin.email == identifier.lower())
        ).first()

        if not admin or not admin.check_password(password) or not admin.is_active:
            if request.is_json:
                return (
                    jsonify(
                        {
                            "success": False,
                            "message": "Invalid username or password.",
                        }
                    ),
                    401,
                )
            flash("Invalid username or password.", "danger")
            return render_template("login.html", form=form), 401

        login_user(admin, remember=remember)
        session.permanent = True
        admin.last_login = datetime.now(timezone.utc)
        log_activity(
            admin_id=admin.id,
            action="LOGIN",
            entity_type="Admin",
            entity_id=admin.id,
            description=f"Administrator {admin.username} signed in",
        )
        db.session.commit()

        next_url = request.args.get("next")
        target = next_url if _is_safe_next_url(next_url) else url_for("dashboard.dashboard_page")

        if request.is_json:
            return jsonify(
                {
                    "success": True,
                    "message": "Login successful.",
                    "redirect_url": target,
                    "admin": admin.to_dict(),
                }
            )
        flash(f"Welcome back, {admin.full_name}!", "success")
        return redirect(target)

    return render_template("login.html", form=form)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """Sign out the current administrator and clear the session."""
    admin_id = current_user.id
    username = current_user.username
    log_activity(
        admin_id=admin_id,
        action="LOGOUT",
        entity_type="Admin",
        entity_id=admin_id,
        description=f"Administrator {username} signed out",
    )
    db.session.commit()
    logout_user()
    session.clear()

    if request.is_json or request.accept_mimetypes.best == "application/json":
        return jsonify({"success": True, "message": "Signed out successfully."})
    flash("You have been signed out safely.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/api/auth/me", methods=["GET"])
@login_required
def current_admin_info():
    """Return current authenticated administrator metadata."""
    return jsonify({"success": True, "data": current_user.to_dict()})
