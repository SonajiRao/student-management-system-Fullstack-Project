"""Dashboard live statistics and CSV report export tests."""

from app.models import Course, Department


def test_dashboard_statistics_reflect_database_changes(app, auth_client):
    stats_before = auth_client.get("/api/dashboard/statistics").get_json()["data"]
    assert stats_before["summary"]["total_students"] == 2
    assert stats_before["summary"]["active_students"] == 1
    assert stats_before["summary"]["inactive_students"] == 1
    assert stats_before["summary"]["total_departments"] == 2

    with app.app_context():
        dept_id = Department.query.filter_by(code="CSE").first().id
        course_id = Course.query.filter_by(code="CSE-BE").first().id

    # Add a new Active student and verify dashboard stats update automatically
    resp = auth_client.post(
        "/api/students",
        json={
            "full_name": "Deepak Rao",
            "email": "deepak@campus.edu",
            "phone": "+91-9811223344",
            "gender": "Male",
            "date_of_birth": "2005-06-18",
            "department_id": dept_id,
            "course_id": course_id,
            "semester": 2,
            "address": "77 Residency Road",
            "admission_date": "2025-08-10",
            "status": "Active",
        },
    )
    assert resp.status_code == 201

    stats_after = auth_client.get("/api/dashboard/statistics").get_json()["data"]
    assert stats_after["summary"]["total_students"] == 3
    assert stats_after["summary"]["active_students"] == 2


def test_reports_and_csv_export(auth_client, client):
    # Unauthenticated request blocked
    assert client.get("/api/reports/students/export").status_code == 401

    # Authenticated JSON report
    rep_resp = auth_client.get("/api/reports/students")
    assert rep_resp.status_code == 200
    assert rep_resp.get_json()["data"]["summary"]["total_students"] == 2

    # Authenticated CSV export
    csv_resp = auth_client.get("/api/reports/students/export")
    assert csv_resp.status_code == 200
    assert "text/csv" in csv_resp.content_type
    assert "attachment; filename=students_report.csv" in csv_resp.headers["Content-Disposition"]
    csv_text = csv_resp.data.decode("utf-8")
    assert "STU-2026-0001" in csv_text
    assert "Alice Johnson" in csv_text
    assert "Bob Miller" in csv_text

    # Filtered CSV export
    filtered_csv = auth_client.get("/api/reports/students/export?status=Active").data.decode("utf-8")
    assert "Alice Johnson" in filtered_csv
    assert "Bob Miller" not in filtered_csv


def test_csv_export_filters_by_department_and_semester(app, auth_client):
    with app.app_context():
        me_id = Department.query.filter_by(code="ME").first().id

    by_dept = auth_client.get(
        f"/api/reports/students/export?department_id={me_id}"
    ).data.decode("utf-8")
    assert "Bob Miller" in by_dept
    assert "Alice Johnson" not in by_dept

    by_sem = auth_client.get("/api/reports/students/export?semester=2").data.decode("utf-8")
    assert "Alice Johnson" in by_sem
    assert "Bob Miller" not in by_sem
