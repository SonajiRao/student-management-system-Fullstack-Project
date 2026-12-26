"""Authentication, authorization, password hashing, and session tests."""

from app.extensions import db
from app.models import Admin


def test_password_is_hashed_not_plaintext(app):
    with app.app_context():
        admin = Admin.query.filter_by(username="testadmin").first()
        assert admin is not None
        assert admin.password_hash != "StrongPass@123"
        assert admin.check_password("StrongPass@123") is True
        assert admin.check_password("WrongPassword") is False


def test_admin_valid_login_and_logout(client):
    login_resp = client.post(
        "/login",
        json={"username": "testadmin", "password": "StrongPass@123"},
    )
    assert login_resp.status_code == 200
    data = login_resp.get_json()
    assert data["success"] is True
    assert data["admin"]["username"] == "testadmin"

    # Authenticated session can access dashboard
    dash_resp = client.get("/dashboard")
    assert dash_resp.status_code == 200

    # Logout clears session
    logout_resp = client.post("/logout", headers={"Accept": "application/json"})
    assert logout_resp.status_code == 200
    assert logout_resp.get_json()["success"] is True

    # Dashboard is now blocked again
    after_logout = client.get("/dashboard")
    assert after_logout.status_code == 302
    assert "/login" in after_logout.headers["Location"]


def test_invalid_login_rejected(client):
    resp = client.post(
        "/login",
        json={"username": "testadmin", "password": "IncorrectPassword"},
    )
    assert resp.status_code == 401
    assert resp.get_json()["success"] is False


def test_unauthorized_dashboard_and_api_access_blocked(client):
    page_resp = client.get("/dashboard")
    assert page_resp.status_code == 302
    assert "/login" in page_resp.headers["Location"]

    api_resp = client.get("/api/students")
    assert api_resp.status_code == 401
    assert api_resp.get_json()["success"] is False


def test_email_login_and_inactive_admin_rejected(app, client):
    email_login = client.post(
        "/login",
        json={"username": "testadmin@college.edu", "password": "StrongPass@123"},
    )
    assert email_login.status_code == 200
    assert email_login.get_json()["success"] is True
    client.post("/logout", headers={"Accept": "application/json"})

    with app.app_context():
        admin = Admin.query.filter_by(username="testadmin").first()
        admin.is_active = False
        db.session.commit()

    blocked = client.post(
        "/login",
        json={"username": "testadmin", "password": "StrongPass@123"},
    )
    assert blocked.status_code == 401
    assert blocked.get_json()["success"] is False
