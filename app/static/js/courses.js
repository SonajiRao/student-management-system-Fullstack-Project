/**
 * Course management page controller: list, department filter, create, update, and safe delete.
 */
(function (window, document) {
  "use strict";

  let courseCache = [];

  async function loadCourses() {
    const { SMSApi, SMSUI } = window;
    const tbody = document.getElementById("coursesTableBody");
    const deptFilter = document.getElementById("courseDeptFilter").value;
    const query = deptFilter ? `?department_id=${encodeURIComponent(deptFilter)}` : "";

    try {
      const res = await SMSApi.get(`/api/courses${query}`);
      courseCache = res.data || [];

      if (courseCache.length === 0) {
        tbody.innerHTML = `
          <tr>
            <td colspan="7" class="text-center py-4 text-muted">No courses found for the selected filter.</td>
          </tr>`;
        return;
      }

      tbody.innerHTML = courseCache
        .map(
          (c) => `
          <tr>
            <td><span class="badge bg-light text-dark border fw-semibold">${SMSUI.escapeHtml(c.code)}</span></td>
            <td class="fw-semibold">${SMSUI.escapeHtml(c.name)}</td>
            <td>${SMSUI.escapeHtml(c.department_name)} (${SMSUI.escapeHtml(c.department_code)})</td>
            <td>${c.duration_semesters} Semesters</td>
            <td>${c.credits}</td>
            <td><span class="badge bg-success-subtle text-success">${c.student_count} Student(s)</span></td>
            <td class="text-end text-nowrap">
              <button type="button" class="btn btn-sm btn-outline-primary js-edit-course"
                      data-id="${c.id}" title="Edit ${SMSUI.escapeHtml(c.name)}"
                      aria-label="Edit ${SMSUI.escapeHtml(c.name)}">
                <i class="bi bi-pencil"></i> Edit
              </button>
              <button type="button" class="btn btn-sm btn-outline-danger js-delete-course"
                      data-id="${c.id}" data-name="${SMSUI.escapeHtml(c.name)}"
                      title="Delete ${SMSUI.escapeHtml(c.name)}"
                      aria-label="Delete ${SMSUI.escapeHtml(c.name)}">
                <i class="bi bi-trash"></i> Delete
              </button>
            </td>
          </tr>
        `
        )
        .join("");
    } catch (err) {
      SMSUI.showToast(err.message || "Failed to load courses.", "danger");
    }
  }

  function openCourseModal(course = null) {
    const form = document.getElementById("courseForm");
    window.SMSUI.clearFormErrors(form);
    document.getElementById("courseModalAlert").classList.add("d-none");

    document.getElementById("courseModalTitle").textContent = course ? "Edit Course" : "Add Course";
    document.getElementById("courseIdField").value = course ? course.id : "";
    document.getElementById("courseCodeField").value = course ? course.code : "";
    document.getElementById("courseNameField").value = course ? course.name : "";
    document.getElementById("courseDeptField").value = course ? String(course.department_id) : "";
    document.getElementById("courseDurationField").value = course ? course.duration_semesters : 8;
    document.getElementById("courseCreditsField").value = course ? course.credits : 160;
    document.getElementById("courseDescField").value = course ? course.description : "";

    bootstrap.Modal.getOrCreateInstance(document.getElementById("courseModal")).show();
  }

  document.addEventListener("DOMContentLoaded", () => {
    const { SMSApi, SMSUI } = window;
    const form = document.getElementById("courseForm");

    document.getElementById("courseDeptFilter").addEventListener("change", loadCourses);
    document.getElementById("addCourseBtn").addEventListener("click", () => openCourseModal(null));

    document.getElementById("coursesTableBody").addEventListener("click", async (e) => {
      const editBtn = e.target.closest(".js-edit-course");
      if (editBtn) {
        const id = Number(editBtn.getAttribute("data-id"));
        const course = courseCache.find((c) => c.id === id);
        if (course) openCourseModal(course);
        return;
      }

      const delBtn = e.target.closest(".js-delete-course");
      if (delBtn) {
        const id = delBtn.getAttribute("data-id");
        const name = delBtn.getAttribute("data-name");
        const confirmed = await SMSUI.confirmAction({
          title: "Delete Course",
          message: `Delete course "${name}"? Courses with enrolled students cannot be deleted.`,
          confirmText: "Delete Course",
        });
        if (!confirmed) return;

        try {
          const res = await SMSApi.del(`/api/courses/${id}`);
          SMSUI.showToast(res.message, "success");
          loadCourses();
        } catch (err) {
          SMSUI.showToast(err.message, "danger");
        }
      }
    });

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      SMSUI.clearFormErrors(form);
      const alertBox = document.getElementById("courseModalAlert");
      alertBox.classList.add("d-none");

      const id = document.getElementById("courseIdField").value;
      const payload = {
        code: document.getElementById("courseCodeField").value.trim(),
        name: document.getElementById("courseNameField").value.trim(),
        department_id: Number(document.getElementById("courseDeptField").value),
        duration_semesters: Number(document.getElementById("courseDurationField").value),
        credits: Number(document.getElementById("courseCreditsField").value),
        description: document.getElementById("courseDescField").value.trim(),
      };

      try {
        const res = id
          ? await SMSApi.put(`/api/courses/${id}`, payload)
          : await SMSApi.post("/api/courses", payload);

        bootstrap.Modal.getOrCreateInstance(document.getElementById("courseModal")).hide();
        SMSUI.showToast(res.message, "success");
        loadCourses();
      } catch (err) {
        if (err.errors) SMSUI.applyFieldErrors(form, err.errors);
        alertBox.textContent = err.message;
        alertBox.classList.remove("d-none");
      }
    });

    loadCourses();
  });
})(window, document);
