"""Course model representing degree or academic programs within a department."""

from datetime import datetime, timezone

from app.extensions import db


class Course(db.Model):
    """Academic course offered under a department."""

    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    department_id = db.Column(
        db.Integer,
        db.ForeignKey("departments.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    duration_semesters = db.Column(db.Integer, nullable=False, default=8)
    credits = db.Column(db.Integer, nullable=False, default=160)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    department = db.relationship("Department", back_populates="courses")
    students = db.relationship("Student", back_populates="course", lazy="dynamic")

    __table_args__ = (
        db.UniqueConstraint("department_id", "name", name="uq_course_dept_name"),
    )

    def to_dict(self) -> dict:
        """Serialize course with department summary and enrolled student count."""
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "department_id": self.department_id,
            "department_name": self.department.name if self.department else None,
            "department_code": self.department.code if self.department else None,
            "duration_semesters": self.duration_semesters,
            "credits": self.credits,
            "description": self.description or "",
            "student_count": self.students.count(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return f"<Course {self.code}: {self.name}>"
