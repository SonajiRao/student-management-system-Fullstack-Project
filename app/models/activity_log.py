"""ActivityLog model tracking administrative actions for audit visibility."""

from datetime import datetime, timezone

from app.extensions import db


class ActivityLog(db.Model):
    """Audit trail of administrative actions shown on the dashboard."""

    __tablename__ = "activity_logs"

    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(
        db.Integer,
        db.ForeignKey("admins.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    action = db.Column(db.String(50), nullable=False, index=True)
    entity_type = db.Column(db.String(50), nullable=False)
    entity_id = db.Column(db.Integer, nullable=True)
    description = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )

    admin = db.relationship("Admin")

    def to_dict(self) -> dict:
        """Serialize activity log entry."""
        return {
            "id": self.id,
            "admin_id": self.admin_id,
            "admin_name": self.admin.full_name if self.admin else "System",
            "action": self.action,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<ActivityLog {self.action}: {self.description}>"
