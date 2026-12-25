"""Flask application factory and core configuration."""

import os
from flask import Flask, jsonify, redirect, render_template, request, url_for
from flask_wtf.csrf import CSRFError
from sqlalchemy import event, text
from sqlalchemy.engine import Engine

from config import config_map
from app.cli import register_cli_commands
from app.extensions import csrf, db, login_manager, migrate
from app.models.admin import Admin
from app.routes import (
    auth_bp,
    courses_bp,
    dashboard_bp,
    departments_bp,
    reports_bp,
    students_bp,
)


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
    """Ensure SQLite enforces foreign key constraints (ON DELETE RESTRICT/SET NULL)."""
    module_name = type(dbapi_connection).__module__
    if "sqlite" in module_name:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__, instance_relative_config=True)

    env_name = config_name or os.environ.get("FLASK_ENV", "development")
    config_cls = config_map.get(env_name, config_map["development"])
    app.config.from_object(config_cls)

    # Ensure instance directory exists for SQLite local storage
    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)

    # Configure Flask-Login
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please sign in to access the Student Management Portal."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(admin_id: str):
        return db.session.get(Admin, int(admin_id))

    @login_manager.unauthorized_handler
    def handle_unauthorized():
        if request.path.startswith("/api/") or request.is_json:
            return (
                jsonify(
                    {
                        "success": False,
                        "message": "Authentication required or session expired. Please sign in again.",
                    }
                ),
                401,
            )
        return redirect(url_for("auth.login", next=request.path))

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(departments_bp)
    app.register_blueprint(courses_bp)
    app.register_blueprint(reports_bp)

    # Register error handlers
    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        if request.path.startswith("/api/") or request.is_json:
            return (
                jsonify(
                    {
                        "success": False,
                        "message": "Security token missing or expired. Please refresh the page.",
                    }
                ),
                400,
            )
        return render_template("login.html", csrf_error=error.description), 400

    @app.errorhandler(404)
    def handle_404(_error):
        if request.path.startswith("/api/"):
            return jsonify({"success": False, "message": "Resource not found."}), 404
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def handle_500(_error):
        db.session.rollback()
        if request.path.startswith("/api/"):
            return (
                jsonify({"success": False, "message": "An unexpected server error occurred."}),
                500,
            )
        return render_template("errors/500.html"), 500

    @app.after_request
    def apply_security_headers(response):
        """Attach baseline HTTP security headers to all responses."""
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    @app.route("/health", methods=["GET"])
    def health_check():
        """Lightweight readiness check for hosting platforms."""
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok"}), 200

    register_cli_commands(app)
    return app
