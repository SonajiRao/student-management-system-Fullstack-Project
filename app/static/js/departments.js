/**
 * Department management page controller: list, create, update, and safe delete.
 */
(function (window, document) {
  "use strict";

  let deptCache = [];

  async function loadDepartments() {
    const { SMSApi, SMSUI } = window;
    const tbody = document.getElementById("departmentsTableBody");

    try {
      const res = await SMSApi.get("/api/departments");
      deptCache = res.data || [];

      if (deptCache.length === 0) {
        tbody.innerHTML = `
          <tr>
            <td colspan="6" class="text-center py-4 text-muted">No departments created yet.</td>
          </tr>`;
        return;
      }

      tbody.innerHTML = deptCache
        .map(
          (d) => `
          <tr>
            <td><span class="badge bg-light text-dark border fw-semibold">${SMSUI.escapeHtml(d.code)}</span></td>
            <td class="fw-semibold">${SMSUI.escapeHtml(d.name)}</td>
            <td>${SMSUI.escapeHtml(d.head_of_department || "—")}</td>
            <td><span class="badge bg-primary-subtle text-primary">${d.course_count} Course(s)</span></td>
            <td><span class="badge bg-success-subtle text-success">${d.student_count} Student(s)</span></td>
            <td class="text-end text-nowrap">
              <button type="button" class="btn btn-sm btn-outline-primary js-edit-dept"
                      data-id="${d.id}" title="Edit ${SMSUI.escapeHtml(d.name)}"
                      aria-label="Edit ${SMSUI.escapeHtml(d.name)}">
                <i class="bi bi-pencil"></i> Edit
              </button>
              <button type="button" class="btn btn-sm btn-outline-danger js-delete-dept"
                      data-id="${d.id}" data-name="${SMSUI.escapeHtml(d.name)}"
                      title="Delete ${SMSUI.escapeHtml(d.name)}"
                      aria-label="Delete ${SMSUI.escapeHtml(d.name)}">
                <i class="bi bi-trash"></i> Delete
              </button>
            </td>
          </tr>
        `
        )
        .join("");
    } catch (err) {
      SMSUI.showToast(err.message || "Failed to load departments.", "danger");
    }
  }

  function openDepartmentModal(dept = null) {
    const form = document.getElementById("departmentForm");
    window.SMSUI.clearFormErrors(form);
    document.getElementById("deptModalAlert").classList.add("d-none");

    document.getElementById("deptModalTitle").textContent = dept
      ? "Edit Department"
      : "Add Department";
    document.getElementById("deptIdField").value = dept ? dept.id : "";
    document.getElementById("deptCodeField").value = dept ? dept.code : "";
    document.getElementById("deptNameField").value = dept ? dept.name : "";
    document.getElementById("deptHodField").value = dept ? dept.head_of_department : "";
    document.getElementById("deptDescField").value = dept ? dept.description : "";

    bootstrap.Modal.getOrCreateInstance(document.getElementById("departmentModal")).show();
  }

  document.addEventListener("DOMContentLoaded", () => {
    const { SMSApi, SMSUI } = window;
    const form = document.getElementById("departmentForm");

    document.getElementById("addDepartmentBtn").addEventListener("click", () => {
      openDepartmentModal(null);
    });

    document.getElementById("departmentsTableBody").addEventListener("click", async (e) => {
      const editBtn = e.target.closest(".js-edit-dept");
      if (editBtn) {
        const id = Number(editBtn.getAttribute("data-id"));
        const dept = deptCache.find((d) => d.id === id);
        if (dept) openDepartmentModal(dept);
        return;
      }

      const delBtn = e.target.closest(".js-delete-dept");
      if (delBtn) {
        const id = delBtn.getAttribute("data-id");
        const name = delBtn.getAttribute("data-name");
        const confirmed = await SMSUI.confirmAction({
          title: "Delete Department",
          message: `Delete department "${name}"? Departments with enrolled students or linked courses are protected.`,
          confirmText: "Delete Department",
        });
        if (!confirmed) return;

        try {
          const res = await SMSApi.del(`/api/departments/${id}`);
          SMSUI.showToast(res.message, "success");
          loadDepartments();
        } catch (err) {
          SMSUI.showToast(err.message, "danger");
        }
      }
    });

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      SMSUI.clearFormErrors(form);
      const alertBox = document.getElementById("deptModalAlert");
      alertBox.classList.add("d-none");

      const id = document.getElementById("deptIdField").value;
      const payload = {
        code: document.getElementById("deptCodeField").value.trim(),
        name: document.getElementById("deptNameField").value.trim(),
        head_of_department: document.getElementById("deptHodField").value.trim(),
        description: document.getElementById("deptDescField").value.trim(),
      };

      try {
        const res = id
          ? await SMSApi.put(`/api/departments/${id}`, payload)
          : await SMSApi.post("/api/departments", payload);

        bootstrap.Modal.getOrCreateInstance(document.getElementById("departmentModal")).hide();
        SMSUI.showToast(res.message, "success");
        loadDepartments();
      } catch (err) {
        if (err.errors) SMSUI.applyFieldErrors(form, err.errors);
        alertBox.textContent = err.message;
        alertBox.classList.remove("d-none");
      }
    });

    loadDepartments();
  });
})(window, document);
