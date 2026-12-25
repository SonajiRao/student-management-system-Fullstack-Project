"""Student CRUD, validation, duplicate prevention, search, filter, and persistence tests."""

from datetime import date

from app.extensions import db
from app.models import Course, Department, Student


def test_create_read_update_delete_student_lifecycle(app, auth_client):
    with app.app_context():
        dept = Department.query.filter_by(code="CSE").first()
        course = Course.query.filter_by(code="CSE-BE").first()
        dept_id, course_id = dept.id, course.id

    # Create student
    create_resp = auth_client.post(
        "/api/students",
        json={
            "full_name": "Charlie Davis",
            "email": "charlie@campus.edu",
            "phone": "+91-9988776655",
            "gender": "Male",
            "date_of_birth": "2005-09-12",
            "department_id": dept_id,
            "course_id": course_id,
            "semester": 2,
            "address": "45 University Road",
            "admission_date": "2025-08-15",
            "status": "Active",
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.get_json()["data"]
    assert created["student_id"].startswith("STU-2025-")
    student_pk = created["id"]

    # View individual student (API + HTML profile page)
    get_resp = auth_client.get(f"/api/students/{student_pk}")
    assert get_resp.status_code == 200
    assert get_resp.get_json()["data"]["email"] == "charlie@campus.edu"

    page_resp = auth_client.get(f"/students/{student_pk}")
    assert page_resp.status_code == 200
    assert b"Charlie Davis" in page_resp.data

    # Update student and verify persistence
    update_resp = auth_client.put(
        f"/api/students/{student_pk}",
        json={
            "full_name": "Charlie M. Davis",
            "email": "charlie@campus.edu",
            "phone": "+91-9988776655",
            "gender": "Male",
            "date_of_birth": "2005-09-12",
            "department_id": dept_id,
            "course_id": course_id,
            "semester": 3,
            "address": "99 Hostel Block B",
            "admission_date": "2025-08-15",
            "status": "Inactive",
        },
    )
    assert update_resp.status_code == 200
    updated = update_resp.get_json()["data"]
    assert updated["full_name"] == "Charlie M. Davis"
    assert updated["semester"] == 3
    assert updated["status"] == "Inactive"

    # Verify DB persistence directly
    with app.app_context():
        persisted = db.session.get(Student, student_pk)
        assert persisted.full_name == "Charlie M. Davis"
        assert persisted.status == "Inactive"

    # Delete student
    del_resp = auth_client.delete(f"/api/students/{student_pk}")
    assert del_resp.status_code == 200
    assert auth_client.get(f"/api/students/{student_pk}").status_code == 404


def test_duplicate_email_and_student_id_rejected(app, auth_client):
    with app.app_context():
        dept = Department.query.filter_by(code="CSE").first()
        course = Course.query.filter_by(code="CSE-BE").first()
        dept_id, course_id = dept.id, course.id

    # Duplicate email (alice@campus.edu already seeded)
    dup_email_resp = auth_client.post(
        "/api/students",
        json={
            "full_name": "Another Alice",
            "email": "alice@campus.edu",
            "phone": "+91-9123456789",
            "gender": "Female",
            "date_of_birth": "2005-01-10",
            "department_id": dept_id,
            "course_id": course_id,
            "semester": 2,
            "address": "12 Park Lane",
            "admission_date": "2025-08-10",
        },
    )
    assert dup_email_resp.status_code == 409
    assert "email" in dup_email_resp.get_json()["errors"]

    # Duplicate explicit student_id (STU-2026-0001 already seeded)
    dup_sid_resp = auth_client.post(
        "/api/students",
        json={
            "student_id": "STU-2026-0001",
            "full_name": "Unique Email Student",
            "email": "unique@campus.edu",
            "phone": "+91-9123456780",
            "gender": "Male",
            "date_of_birth": "2005-01-10",
            "department_id": dept_id,
            "course_id": course_id,
            "semester": 2,
            "address": "12 Park Lane",
            "admission_date": "2025-08-10",
        },
    )
    assert dup_sid_resp.status_code == 409
    assert "student_id" in dup_sid_resp.get_json()["errors"]


def test_student_validation_and_department_course_mismatch(app, auth_client):
    with app.app_context():
        dept_cs = Department.query.filter_by(code="CSE").first()
        course_me = Course.query.filter_by(code="ME-BE").first()
        dept_cs_id, course_me_id = dept_cs.id, course_me.id

    # Invalid email, phone, and mismatched department/course
    resp = auth_client.post(
        "/api/students",
        json={
            "full_name": "A",
            "email": "not-an-email",
            "phone": "123",
            "gender": "Unknown",
            "date_of_birth": "2030-01-01",
            "department_id": dept_cs_id,
            "course_id": course_me_id,
            "semester": 12,
            "address": "ab",
            "admission_date": "2025-08-01",
        },
    )
    assert resp.status_code == 400
    errors = resp.get_json()["errors"]
    assert "full_name" in errors
    assert "email" in errors
    assert "phone" in errors
    assert "semester" in errors

    # Valid fields except mismatched course for department
    mismatch_resp = auth_client.post(
        "/api/students",
        json={
            "full_name": "Valid Name",
            "email": "valid@campus.edu",
            "phone": "+91-9876543219",
            "gender": "Male",
            "date_of_birth": "2005-05-05",
            "department_id": dept_cs_id,
            "course_id": course_me_id,
            "semester": 2,
            "address": "123 Main Street",
            "admission_date": "2025-08-01",
        },
    )
    assert mismatch_resp.status_code == 400
    assert "course_id" in mismatch_resp.get_json()["errors"]


def test_search_filter_sort_and_pagination(app, auth_client):
    # Search by name
    res_name = auth_client.get("/api/students?q=Alice").get_json()["data"]
    assert res_name["pagination"]["total"] == 1
    assert res_name["items"][0]["full_name"] == "Alice Johnson"

    # Search by student ID
    res_sid = auth_client.get("/api/students?q=STU-2026-0002").get_json()["data"]
    assert res_sid["pagination"]["total"] == 1
    assert res_sid["items"][0]["full_name"] == "Bob Miller"

    # Filter by status
    res_status = auth_client.get("/api/students?status=Inactive").get_json()["data"]
    assert res_status["pagination"]["total"] == 1
    assert res_status["items"][0]["full_name"] == "Bob Miller"

    # Sort ascending by full_name & paginate with per_page=1
    res_page1 = auth_client.get(
        "/api/students?sort_by=full_name&sort_order=asc&page=1&per_page=1"
    ).get_json()["data"]
    assert res_page1["pagination"]["pages"] == 2
    assert res_page1["items"][0]["full_name"] == "Alice Johnson"

    res_page2 = auth_client.get(
        "/api/students?sort_by=full_name&sort_order=asc&page=2&per_page=1"
    ).get_json()["data"]
    assert res_page2["items"][0]["full_name"] == "Bob Miller"


def test_student_edge_case_date_gender_and_status_validation(app, auth_client):
    with app.app_context():
        dept_id = Department.query.filter_by(code="CSE").first().id
        course_id = Course.query.filter_by(code="CSE-BE").first().id

    resp = auth_client.post(
        "/api/students",
        json={
            "full_name": "Edge Case Student",
            "email": "edge@campus.edu",
            "phone": "+91-9876543219",
            "gender": "InvalidGender",
            "date_of_birth": "2006-05-10",
            "department_id": dept_id,
            "course_id": course_id,
            "semester": 2,
            "address": "123 Campus Street",
            "admission_date": "2006-05-10",
            "status": "Suspended",
        },
    )
    assert resp.status_code == 400
    errors = resp.get_json()["errors"]
    assert "gender" in errors
    assert "admission_date" in errors
    assert "status" in errors

    future_adm = auth_client.post(
        "/api/students",
        json={
            "full_name": "Future Student",
            "email": "future@campus.edu",
            "phone": "+91-9876543218",
            "gender": "Female",
            "date_of_birth": "2005-05-10",
            "department_id": dept_id,
            "course_id": course_id,
            "semester": 2,
            "address": "123 Campus Street",
            "admission_date": "2099-01-01",
            "status": "Active",
        },
    )
    assert future_adm.status_code == 400
    assert "admission_date" in future_adm.get_json()["errors"]


def test_search_by_email_and_sort_by_admission_date(auth_client):
    by_email = auth_client.get("/api/students?q=bob@campus.edu").get_json()["data"]
    assert by_email["pagination"]["total"] == 1
    assert by_email["items"][0]["student_id"] == "STU-2026-0002"

    asc = auth_client.get(
        "/api/students?sort_by=admission_date&sort_order=asc"
    ).get_json()["data"]["items"]
    assert asc[0]["full_name"] == "Bob Miller"
    assert asc[1]["full_name"] == "Alice Johnson"

    desc = auth_client.get(
        "/api/students?sort_by=admission_date&sort_order=desc"
    ).get_json()["data"]["items"]
    assert desc[0]["full_name"] == "Alice Johnson"


def test_next_student_id_preview_endpoint(auth_client, client):
    unauth = client.get("/api/students/next-id")
    assert unauth.status_code == 401

    resp = auth_client.get("/api/students/next-id")
    assert resp.status_code == 200
    payload = resp.get_json()
    assert payload["success"] is True
    assert payload["data"]["student_id"].startswith(f"STU-{date.today().year}-")
