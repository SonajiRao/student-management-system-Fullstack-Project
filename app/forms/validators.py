"""Server-side form classes and payload validators."""

import re
from datetime import date, datetime
from email_validator import EmailNotValidError, validate_email
from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Length

PHONE_PATTERN = re.compile(r"^\+?[0-9\-\s()]{10,18}$")
CODE_PATTERN = re.compile(r"^[A-Za-z0-9\-]{2,20}$")
ALLOWED_GENDERS = {"Male", "Female", "Other"}
ALLOWED_STATUSES = {"Active", "Inactive", "Graduated"}


class LoginForm(FlaskForm):
    """Administrator login form protected by Flask-WTF CSRF token."""

    username = StringField(
        "Username or Email",
        validators=[
            DataRequired(message="Username or email is required."),
            Length(min=2, max=120),
        ],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Password is required.")],
    )
    remember = BooleanField("Keep me signed in")
    submit = SubmitField("Sign In")


def _parse_iso_date(value: str, field_label: str) -> tuple[date | None, str | None]:
    """Parse YYYY-MM-DD date string safely."""
    if not value or not isinstance(value, str):
        return None, f"{field_label} is required."
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date(), None
    except ValueError:
        return None, f"{field_label} must be a valid date in YYYY-MM-DD format."


def validate_student_payload(data: dict, is_update: bool = False) -> tuple[dict, dict]:
    """Validate and normalize student payload; returns (cleaned_data, errors)."""
    errors: dict[str, str] = {}
    cleaned: dict = {}

    full_name = str(data.get("full_name", "")).strip()
    if not full_name:
        errors["full_name"] = "Full name is required."
    elif len(full_name) < 2 or len(full_name) > 120:
        errors["full_name"] = "Full name must be between 2 and 120 characters."
    else:
        cleaned["full_name"] = full_name

    # Optional explicit student_id (auto-generated on create if omitted)
    raw_student_id = str(data.get("student_id", "")).strip()
    if raw_student_id:
        if not CODE_PATTERN.match(raw_student_id):
            errors["student_id"] = (
                "Student ID must be 2-20 characters using letters, numbers, or hyphens."
            )
        else:
            cleaned["student_id"] = raw_student_id.upper()

    raw_email = str(data.get("email", "")).strip().lower()
    if not raw_email:
        errors["email"] = "Email address is required."
    else:
        try:
            valid = validate_email(raw_email, check_deliverability=False)
            cleaned["email"] = valid.normalized.lower()
        except EmailNotValidError:
            errors["email"] = "Please enter a valid email address."

    phone = str(data.get("phone", "")).strip()
    digits_only = re.sub(r"\D", "", phone)
    if not phone:
        errors["phone"] = "Phone number is required."
    elif not PHONE_PATTERN.match(phone) or len(digits_only) < 10 or len(digits_only) > 15:
        errors["phone"] = "Phone number must contain 10 to 15 digits."
    else:
        cleaned["phone"] = phone

    gender = str(data.get("gender", "")).strip()
    if gender not in ALLOWED_GENDERS:
        errors["gender"] = "Gender must be Male, Female, or Other."
    else:
        cleaned["gender"] = gender

    dob, dob_err = _parse_iso_date(str(data.get("date_of_birth", "")), "Date of birth")
    if dob_err:
        errors["date_of_birth"] = dob_err
    elif dob:
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        if dob >= today:
            errors["date_of_birth"] = "Date of birth must be in the past."
        elif age < 15 or age > 100:
            errors["date_of_birth"] = "Student age must be between 15 and 100 years."
        else:
            cleaned["date_of_birth"] = dob

    try:
        department_id = int(data.get("department_id", 0))
        if department_id <= 0:
            raise ValueError
        cleaned["department_id"] = department_id
    except (TypeError, ValueError):
        errors["department_id"] = "Please select a valid department."

    try:
        course_id = int(data.get("course_id", 0))
        if course_id <= 0:
            raise ValueError
        cleaned["course_id"] = course_id
    except (TypeError, ValueError):
        errors["course_id"] = "Please select a valid course."

    try:
        semester = int(data.get("semester", 0))
        if semester < 1 or semester > 8:
            raise ValueError
        cleaned["semester"] = semester
    except (TypeError, ValueError):
        errors["semester"] = "Semester must be an integer between 1 and 8."

    address = str(data.get("address", "")).strip()
    if not address:
        errors["address"] = "Address is required."
    elif len(address) < 5 or len(address) > 500:
        errors["address"] = "Address must be between 5 and 500 characters."
    else:
        cleaned["address"] = address

    adm_date, adm_err = _parse_iso_date(
        str(data.get("admission_date", "")), "Admission date"
    )
    if adm_err:
        errors["admission_date"] = adm_err
    elif adm_date:
        if adm_date > date.today():
            errors["admission_date"] = "Admission date cannot be in the future."
        elif dob and adm_date <= dob:
            errors["admission_date"] = "Admission date must be after date of birth."
        else:
            cleaned["admission_date"] = adm_date

    status = str(data.get("status", "Active")).strip() or "Active"
    if status not in ALLOWED_STATUSES:
        errors["status"] = "Status must be Active, Inactive, or Graduated."
    else:
        cleaned["status"] = status

    return cleaned, errors


def validate_department_payload(data: dict) -> tuple[dict, dict]:
    """Validate and normalize department creation/update payload."""
    errors: dict[str, str] = {}
    cleaned: dict = {}

    code = str(data.get("code", "")).strip().upper()
    if not code:
        errors["code"] = "Department code is required."
    elif not CODE_PATTERN.match(code):
        errors["code"] = "Code must be 2-20 alphanumeric characters or hyphens."
    else:
        cleaned["code"] = code

    name = str(data.get("name", "")).strip()
    if not name:
        errors["name"] = "Department name is required."
    elif len(name) < 2 or len(name) > 120:
        errors["name"] = "Department name must be between 2 and 120 characters."
    else:
        cleaned["name"] = name

    hod = str(data.get("head_of_department", "")).strip()
    if len(hod) > 120:
        errors["head_of_department"] = "Head of Department cannot exceed 120 characters."
    else:
        cleaned["head_of_department"] = hod

    description = str(data.get("description", "")).strip()
    if len(description) > 500:
        errors["description"] = "Description cannot exceed 500 characters."
    else:
        cleaned["description"] = description

    return cleaned, errors


def validate_course_payload(data: dict) -> tuple[dict, dict]:
    """Validate and normalize course creation/update payload."""
    errors: dict[str, str] = {}
    cleaned: dict = {}

    code = str(data.get("code", "")).strip().upper()
    if not code:
        errors["code"] = "Course code is required."
    elif not CODE_PATTERN.match(code):
        errors["code"] = "Course code must be 2-20 alphanumeric characters or hyphens."
    else:
        cleaned["code"] = code

    name = str(data.get("name", "")).strip()
    if not name:
        errors["name"] = "Course name is required."
    elif len(name) < 2 or len(name) > 120:
        errors["name"] = "Course name must be between 2 and 120 characters."
    else:
        cleaned["name"] = name

    try:
        department_id = int(data.get("department_id", 0))
        if department_id <= 0:
            raise ValueError
        cleaned["department_id"] = department_id
    except (TypeError, ValueError):
        errors["department_id"] = "A valid department must be selected."

    try:
        duration = int(data.get("duration_semesters", 8))
        if duration < 1 or duration > 12:
            raise ValueError
        cleaned["duration_semesters"] = duration
    except (TypeError, ValueError):
        errors["duration_semesters"] = "Duration must be between 1 and 12 semesters."

    try:
        credits = int(data.get("credits", 160))
        if credits < 1 or credits > 400:
            raise ValueError
        cleaned["credits"] = credits
    except (TypeError, ValueError):
        errors["credits"] = "Credits must be between 1 and 400."

    description = str(data.get("description", "")).strip()
    if len(description) > 500:
        errors["description"] = "Description cannot exceed 500 characters."
    else:
        cleaned["description"] = description

    return cleaned, errors
