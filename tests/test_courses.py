"""Course CRUD, department filter, and delete-protection tests."""

from app.models import Course, Department


def test_course_crud_and_delete_protection(app, auth_client):
    with app.app_context():
        cse = Department.query.filter_by(code="CSE").first()
        cse_course = Course.query.filter_by(code="CSE-BE").first()
        cse_id, cse_course_id = cse.id, cse_course.id

    # Filter courses by department
    filtered = auth_client.get(f"/api/courses?department_id={cse_id}").get_json()["data"]
    assert len(filtered) == 1
    assert filtered[0]["code"] == "CSE-BE"

    # Cannot delete course with enrolled students
    del_enrolled = auth_client.delete(f"/api/courses/{cse_course_id}")
    assert del_enrolled.status_code == 409

    # Create new course under CSE
    create_resp = auth_client.post(
        "/api/courses",
        json={
            "code": "CSE-DS",
            "name": "B.E. Data Science",
            "department_id": cse_id,
            "duration_semesters": 8,
            "credits": 160,
        },
    )
    assert create_resp.status_code == 201
    new_course_id = create_resp.get_json()["data"]["id"]

    # Update course
    upd_resp = auth_client.put(
        f"/api/courses/{new_course_id}",
        json={
            "code": "CSE-DS",
            "name": "B.E. Data Science & Analytics",
            "department_id": cse_id,
            "duration_semesters": 8,
            "credits": 164,
        },
    )
    assert upd_resp.status_code == 200
    assert upd_resp.get_json()["data"]["credits"] == 164

    # Delete empty course succeeds
    del_resp = auth_client.delete(f"/api/courses/{new_course_id}")
    assert del_resp.status_code == 200


def test_duplicate_course_code_and_same_department_name_conflict(app, auth_client):
    with app.app_context():
        cse_id = Department.query.filter_by(code="CSE").first().id

    dup_code = auth_client.post(
        "/api/courses",
        json={
            "code": "cse-be",
            "name": "Unique Course Title",
            "department_id": cse_id,
        },
    )
    assert dup_code.status_code == 409
    assert "code" in dup_code.get_json()["errors"]

    dup_name = auth_client.post(
        "/api/courses",
        json={
            "code": "CSE-UNQ",
            "name": "b.e. computer science",
            "department_id": cse_id,
        },
    )
    assert dup_name.status_code == 409
    assert "name" in dup_name.get_json()["errors"]
