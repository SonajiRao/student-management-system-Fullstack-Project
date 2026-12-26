/**
 * Add & Edit Student form controller: dynamic department->course dropdown,
 * client-side validation, and Fetch API submission with server-side field error mapping.
 */
(function (window, document) {
  "use strict";

  function filterCoursesByDepartment(deptSelect, courseSelect, preserveCourseId = null) {
    const selectedDept = deptSelect.value;
    const allOptions = Array.from(courseSelect.querySelectorAll("option[data-department-id]"));

    allOptions.forEach((opt) => {
      const matches = !selectedDept || opt.getAttribute("data-department-id") === selectedDept;
      opt.hidden = !matches;
      opt.disabled = !matches;
    });

    const currentOpt = courseSelect.selectedOptions[0];
    if (
      currentOpt &&
      currentOpt.value &&
      currentOpt.getAttribute("data-department-id") !== selectedDept
    ) {
      courseSelect.value = "";
    }

    if (preserveCourseId) {
      const target = courseSelect.querySelector(`option[value="${preserveCourseId}"]`);
      if (target && !target.disabled) {
        courseSelect.value = String(preserveCourseId);
      }
    }
  }

  function validateClientSide(form) {
    const errors = {};
    const fullName = form.full_name.value.trim();
    const email = form.email.value.trim();
    const phone = form.phone.value.trim();
    const dob = form.date_of_birth.value;
    const admDate = form.admission_date.value;

    if (fullName.length < 2) errors.full_name = "Full name must be at least 2 characters.";
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      errors.email = "Please enter a valid email address.";
    }
    const digits = phone.replace(/\D/g, "");
    if (digits.length < 10 || digits.length > 15) {
      errors.phone = "Phone number must have 10 to 15 digits.";
    }
    if (!form.gender.value) errors.gender = "Please select a gender.";
    if (!dob) errors.date_of_birth = "Date of birth is required.";
    if (!form.department_id.value) errors.department_id = "Please select a department.";
    if (!form.course_id.value) errors.course_id = "Please select a course.";
    if (!form.semester.value) errors.semester = "Please select a semester.";
    if (form.address.value.trim().length < 5) {
      errors.address = "Address must be at least 5 characters.";
    }
    if (!admDate) errors.admission_date = "Admission date is required.";
    if (dob && admDate && admDate <= dob) {
      errors.admission_date = "Admission date must be after date of birth.";
    }
    return errors;
  }

  document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("studentForm");
    if (!form) return;

    const deptSelect = document.getElementById("department_id");
    const courseSelect = document.getElementById("course_id");
    const initialCourseId = courseSelect.getAttribute("data-selected") || null;

    filterCoursesByDepartment(deptSelect, courseSelect, initialCourseId);
    deptSelect.addEventListener("change", () => filterCoursesByDepartment(deptSelect, courseSelect));

    if (form.getAttribute("data-mode") === "create") {
      if (form.admission_date && !form.admission_date.value) {
        form.admission_date.value = new Date().toISOString().split("T")[0];
      }
      if (form.student_id && !form.student_id.value) {
        window.SMSApi.get("/api/students/next-id")
          .then((res) => {
            if (res && res.data && res.data.student_id) {
              form.student_id.placeholder = `Auto: ${res.data.student_id}`;
            }
          })
          .catch(() => {});
      }
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const { SMSApi, SMSUI } = window;
      const alertBox = document.getElementById("formErrorAlert");
      const submitBtn = document.getElementById("submitStudentBtn");

      SMSUI.clearFormErrors(form);
      if (alertBox) alertBox.classList.add("d-none");

      const clientErrors = validateClientSide(form);
      if (Object.keys(clientErrors).length > 0) {
        SMSUI.applyFieldErrors(form, clientErrors);
        SMSUI.showToast("Please fix the highlighted fields.", "warning");
        return;
      }

      const mode = form.getAttribute("data-mode");
      const studentPk = form.getAttribute("data-student-id");
      const payload = {
        full_name: form.full_name.value.trim(),
        email: form.email.value.trim(),
        phone: form.phone.value.trim(),
        gender: form.gender.value,
        date_of_birth: form.date_of_birth.value,
        department_id: Number(form.department_id.value),
        course_id: Number(form.course_id.value),
        semester: Number(form.semester.value),
        address: form.address.value.trim(),
        admission_date: form.admission_date.value,
        status: form.status ? form.status.value : "Active",
      };

      if (form.student_id && form.student_id.value.trim()) {
        payload.student_id = form.student_id.value.trim();
      }

      submitBtn.disabled = true;
      const originalText = submitBtn.innerHTML;
      submitBtn.innerHTML =
        '<span class="spinner-border spinner-border-sm me-2"></span>Saving...';

      try {
        let res;
        if (mode === "edit" && studentPk) {
          res = await SMSApi.put(`/api/students/${studentPk}`, payload);
        } else {
          res = await SMSApi.post("/api/students", payload);
        }
        SMSUI.showToast(res.message || "Student saved successfully.", "success");
        setTimeout(() => {
          window.location.href = `/students/${res.data.id}`;
        }, 600);
      } catch (err) {
        if (err.errors && Object.keys(err.errors).length > 0) {
          SMSUI.applyFieldErrors(form, err.errors);
        }
        if (alertBox) {
          alertBox.textContent = err.message || "Unable to save student record.";
          alertBox.classList.remove("d-none");
        }
        SMSUI.showToast(err.message || "Validation error.", "danger");
      } finally {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalText;
      }
    });
  });
})(window, document);
