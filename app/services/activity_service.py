"""Service helper for recording administrative audit log entries."""

from app.extensions import db
from app.models.activity_log import ActivityLog


def log_activity(
    admin_id: int | None,
    action: str,
    entity_type: str,
    description: str,
    entity_id: int | None = None,
) -> None:
    """Create and persist an activity log record safely."""
    entry = ActivityLog(
        admin_id=admin_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        description=description[:255],
    )
    db.session.add(entry)
