"""Shared route helpers for consistent JSON responses and error handling."""

from functools import wraps
from flask import jsonify, request

from app.services.student_service import ServiceError


def parse_optional_int(value: str | None) -> int | None:
    """Safely parse an optional positive integer query parameter."""
    if value is None or str(value).strip() == "":
        return None
    try:
        parsed = int(value)
        return parsed if parsed > 0 else None
    except ValueError:
        return None


def get_json_body() -> dict:
    """Return request JSON body as a dictionary, raising ServiceError if malformed."""
    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        raise ServiceError("Request body must be valid JSON.", status_code=400)
    return data


def handle_api_errors(func):
    """Decorator converting ServiceError exceptions into structured JSON responses."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ServiceError as err:
            payload = {"success": False, "message": err.message}
            if err.errors:
                payload["errors"] = err.errors
            return jsonify(payload), err.status_code

    return wrapper
