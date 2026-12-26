"""API error-handling tests for malformed JSON payloads and 404 responses."""


def test_malformed_json_returns_400(auth_client):
    for endpoint in ("/api/students", "/api/departments", "/api/courses"):
        resp = auth_client.post(
            endpoint,
            data="not-valid-json",
            content_type="application/json",
        )
        assert resp.status_code == 400
        assert resp.get_json()["success"] is False


def test_missing_resources_return_404_json(auth_client):
    for endpoint in (
        "/api/students/99999",
        "/api/departments/99999",
        "/api/courses/99999",
    ):
        resp = auth_client.get(endpoint)
        assert resp.status_code == 404
        assert resp.get_json()["success"] is False

    del_resp = auth_client.delete("/api/students/99999")
    assert del_resp.status_code == 404
    assert del_resp.get_json()["success"] is False
