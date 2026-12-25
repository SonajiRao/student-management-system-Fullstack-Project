"""Department CRUD and relational delete-protection tests."""

from app.models import Department


def test_department_crud_and_delete_protection(app, auth_client):
    # List seeded departments
    list_resp = auth_client.get("/api/departments")
    assert list_resp.status_code == 200
    depts = list_resp.get_json()["data"]
    assert len(depts) == 2

    # Attempting to delete department with enrolled students must fail with 409
    with app.app_context():
        cse = Department.query.filter_by(code="CSE").first()
        cse_id = cse.id

    protected_resp = auth_client.delete(f"/api/departments/{cse_id}")
    assert protected_resp.status_code == 409

    # Create a new empty department
    create_resp = auth_client.post(
        "/api/departments",
        json={
            "code": "BT",
            "name": "Biotechnology",
            "head_of_department": "Dr. Franklin",
            "description": "Bioengineering and genetics",
        },
    )
    assert create_resp.status_code == 201
    new_dept = create_resp.get_json()["data"]
    assert new_dept["student_count"] == 0

    # Update department
    upd_resp = auth_client.put(
        f"/api/departments/{new_dept['id']}",
        json={
            "code": "BT",
            "name": "Biotechnology & Life Sciences",
            "head_of_department": "Dr. R. Franklin",
            "description": "Updated description",
        },
    )
    assert upd_resp.status_code == 200
    assert upd_resp.get_json()["data"]["name"] == "Biotechnology & Life Sciences"

    # Empty department can be deleted cleanly
    del_resp = auth_client.delete(f"/api/departments/{new_dept['id']}")
    assert del_resp.status_code == 200


def test_duplicate_department_code_and_name_conflict(auth_client):
    dup_code = auth_client.post(
        "/api/departments",
        json={"code": "cse", "name": "Unique Dept Name"},
    )
    assert dup_code.status_code == 409
    assert "code" in dup_code.get_json()["errors"]

    dup_name = auth_client.post(
        "/api/departments",
        json={"code": "NEWD", "name": "computer science"},
    )
    assert dup_name.status_code == 409
    assert "name" in dup_name.get_json()["errors"]
