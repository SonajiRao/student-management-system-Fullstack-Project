"""Tests for Flask CLI commands: init-db, create-admin, and seed-db."""

from app.models import Admin, Course, Department, Student


def test_cli_init_create_admin_and_seed_idempotency(app, monkeypatch):
    runner = app.test_cli_runner()

    init_res = runner.invoke(args=["init-db"])
    assert init_res.exit_code == 0
    assert "Database tables initialized successfully." in init_res.output

    admin_res = runner.invoke(
        args=[
            "create-admin",
            "--username",
            "cliadmin",
            "--email",
            "cliadmin@college.edu",
            "--full-name",
            "CLI Admin",
            "--password",
            "CliPass@2026!",
        ]
    )
    assert admin_res.exit_code == 0
    assert "created successfully" in admin_res.output

    # Running create-admin again for same username skips cleanly
    dup_admin_res = runner.invoke(
        args=[
            "create-admin",
            "--username",
            "cliadmin",
            "--email",
            "cliadmin@college.edu",
            "--full-name",
            "CLI Admin",
            "--password",
            "CliPass@2026!",
        ]
    )
    assert dup_admin_res.exit_code == 0
    assert "already exists" in dup_admin_res.output

    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    seed_res = runner.invoke(args=["seed-db"])
    assert seed_res.exit_code == 0
    assert "Seed complete:" in seed_res.output

    with app.app_context():
        assert Admin.query.filter_by(username="cliadmin").count() == 1
        assert Department.query.count() >= 5
        assert Course.query.count() >= 7
        assert Student.query.count() >= 12
