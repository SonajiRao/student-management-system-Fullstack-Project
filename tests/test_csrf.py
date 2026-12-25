"""Tests verifying Flask-WTF CSRF token enforcement on forms and API mutations."""

import re


def test_csrf_protection_blocks_missing_token_and_allows_valid_token(app):
    app.config["WTF_CSRF_ENABLED"] = True
    csrf_client = app.test_client()

    # POST /login without CSRF token must be rejected with 400
    no_token_login = csrf_client.post(
        "/login",
        data={"username": "testadmin", "password": "StrongPass@123"},
    )
    assert no_token_login.status_code == 400

    # Extract valid CSRF token from GET /login
    login_html = csrf_client.get("/login").data.decode("utf-8")
    match = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', login_html)
    assert match is not None

    valid_login = csrf_client.post(
        "/login",
        data={
            "csrf_token": match.group(1),
            "username": "testadmin",
            "password": "StrongPass@123",
        },
        follow_redirects=True,
    )
    assert valid_login.status_code == 200
    assert b"Administrator Dashboard" in valid_login.data

    # Extract meta CSRF token and confirm API POST without X-CSRFToken fails 400
    dash_html = valid_login.data.decode("utf-8")
    meta_match = re.search(r'<meta name="csrf-token" content="([^"]+)"', dash_html)
    assert meta_match is not None

    missing_header = csrf_client.post(
        "/api/departments",
        json={"code": "AI", "name": "Artificial Intelligence"},
    )
    assert missing_header.status_code == 400

    valid_header = csrf_client.post(
        "/api/departments",
        headers={"X-CSRFToken": meta_match.group(1)},
        json={"code": "AI", "name": "Artificial Intelligence"},
    )
    assert valid_header.status_code == 201
