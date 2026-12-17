"""Department model representing academic departments."""

from datetime import datetime, timezone

from app.extensions import db


class Department(db.Model):
    """Academic department (e.g., Computer Science, Mechanical Engineering)."""

    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), unique=True, nullable=False, index=True)
    head_of_department = db.Column(db.String(120), nullable=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    courses = db.relationship("Course", back_populates="department", lazy="dynamic")
    students = db.relationship("Student", back_populates="department", lazy="dynamic")

    def to_dict(self) -> dict:
        """Serialize department with live student and course counts."""
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "head_of_department": self.head_of_department or "",
            "description": self.description or "",
            "student_count": self.students.count(),
            "course_count": self.courses.count(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<Department {self.code}: {self.name}>"
