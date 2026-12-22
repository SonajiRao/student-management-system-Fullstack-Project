"""Standalone helper script to initialize the database, initial admin, and demo records."""

import os
from app import create_app
from app.cli import ensure_initial_admin, seed_sample_data
from app.extensions import db


def main():
    app = create_app(os.environ.get("FLASK_ENV", "development"))
    with app.app_context():
        db.create_all()
        if os.environ.get("ADMIN_PASSWORD"):
            admin, created = ensure_initial_admin()
            state = "created" if created else "already exists"
            print(f"[OK] Admin '{admin.username}' {state}.")
        else:
            print(
                "[INFO] ADMIN_PASSWORD not found in environment. "
                "Run `flask create-admin` to create your administrator account."
            )

        summary = seed_sample_data()
        print(
            "[OK] Sample data ready: "
            f"+{summary['departments_created']} departments, "
            f"+{summary['courses_created']} courses, "
            f"+{summary['students_created']} students."
        )


if __name__ == "__main__":
    main()
