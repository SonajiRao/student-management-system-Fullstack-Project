"""Integration tests verifying all protected HTML pages render cleanly for authenticated admins."""


def test_all_portal_pages_render(auth_client, client):
    # Unauthenticated root redirects to login
    root_unauth = client.get("/")
    assert root_unauth.status_code == 302
    assert "/login" in root_unauth.headers["Location"]

    # Login page renders publicly
    login_page = client.get("/login")
    assert login_page.status_code == 200
    assert b"Student Management Portal" in login_page.data

    # Authenticated pages render 200
    routes_and_markers = [
        ("/dashboard", b"Administrator Dashboard"),
        ("/students", b"Student Directory"),
        ("/students/add", b"Register New Student"),
        ("/students/1", b"Alice Johnson"),
        ("/students/1/edit", b"Edit Student Record"),
        ("/departments", b"Department Management"),
        ("/courses", b"Course Management"),
        ("/reports", b"Institutional Reports"),
    ]
    for path, marker in routes_and_markers:
        resp = auth_client.get(path)
        assert resp.status_code == 200, f"Expected 200 on {path}, got {resp.status_code}"
        assert marker in resp.data

    # 404 page renders cleanly
    not_found = auth_client.get("/students/99999")
    assert not_found.status_code == 404
    assert b"Requested Resource Not Found" in not_found.data


def test_health_endpoint_returns_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_security_headers_present(client):
    resp = client.get("/login")
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
