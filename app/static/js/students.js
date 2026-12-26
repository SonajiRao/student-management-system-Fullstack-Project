/**
 * Student directory page controller: search, filtering, sorting, pagination, and delete.
 */
(function (window, document) {
  "use strict";

  const state = {
    page: 1,
    perPage: 10,
    debounceTimer: null,
  };

  function getQueryParams() {
    const params = new URLSearchParams();
    const q = document.getElementById("searchInput").value.trim();
    const departmentId = document.getElementById("departmentFilter").value;
    const courseId = document.getElementById("courseFilter").value;
    const semester = document.getElementById("semesterFilter").value;
    const status = document.getElementById("statusFilter").value;
    const sortBy = document.getElementById("sortBySelect").value;
    const sortOrder = document.getElementById("sortOrderSelect").value;

    if (q) params.set("q", q);
    if (departmentId) params.set("department_id", departmentId);
    if (courseId) params.set("course_id", courseId);
    if (semester) params.set("semester", semester);
    if (status) params.set("status", status);
    params.set("sort_by", sortBy);
    params.set("sort_order", sortOrder);
    params.set("page", String(state.page));
    params.set("per_page", String(state.perPage));
    return params.toString();
  }

  async function loadStudents() {
    const { SMSApi, SMSUI } = window;
    const tbody = document.getElementById("studentsTableBody");
    const loadingEl = document.getElementById("studentsLoading");
    const countLabel = document.getElementById("studentsCountLabel");

    try {
      if (loadingEl) loadingEl.classList.remove("d-none");
      const res = await SMSApi.get(`/api/students?${getQueryParams()}`);
      const { items, pagination } = res.data;

      if (countLabel) {
        countLabel.textContent = `Showing ${items.length} of ${pagination.total} student(s)`;
      }

      if (!items || items.length === 0) {
        tbody.innerHTML = `
          <tr>
            <td colspan="8" class="text-center py-5 text-muted">
              <i class="bi bi-people fs-2 d-block mb-2"></i>
              No student records match your current search or filter criteria.
            </td>
          </tr>
        `;
        renderPagination(pagination);
        return;
      }

      tbody.innerHTML = items
        .map(
          (s) => `
          <tr>
            <td><span class="fw-semibold text-primary">${SMSUI.escapeHtml(s.student_id)}</span></td>
            <td>
              <a href="/students/${s.id}" class="text-decoration-none fw-semibold text-dark">
                ${SMSUI.escapeHtml(s.full_name)}
              </a>
              <div class="small text-muted">${SMSUI.escapeHtml(s.email)}</div>
            </td>
            <td>${SMSUI.escapeHtml(s.phone)}</td>
            <td>${SMSUI.escapeHtml(s.department_code || s.department_name)}</td>
            <td>${SMSUI.escapeHtml(s.course_name)}</td>
            <td>Sem ${s.semester}</td>
            <td>${SMSUI.statusBadge(s.status)}</td>
            <td class="text-end text-nowrap">
              <a href="/students/${s.id}" class="btn btn-sm btn-outline-secondary"
                 title="View Profile" aria-label="View profile of ${SMSUI.escapeHtml(s.full_name)}">
                <i class="bi bi-eye"></i>
              </a>
              <a href="/students/${s.id}/edit" class="btn btn-sm btn-outline-primary"
                 title="Edit Student" aria-label="Edit ${SMSUI.escapeHtml(s.full_name)}">
                <i class="bi bi-pencil"></i>
              </a>
              <button type="button" class="btn btn-sm btn-outline-danger js-delete-student"
                data-id="${s.id}" data-name="${SMSUI.escapeHtml(s.full_name)}"
                data-sid="${SMSUI.escapeHtml(s.student_id)}" title="Delete Student"
                aria-label="Delete ${SMSUI.escapeHtml(s.full_name)}">
                <i class="bi bi-trash"></i>
              </button>
            </td>
          </tr>
        `
        )
        .join("");

      renderPagination(pagination);
    } catch (err) {
      tbody.innerHTML = `
        <tr>
          <td colspan="8" class="text-center py-4 text-danger">
            ${SMSUI.escapeHtml(err.message || "Unable to load students.")}
          </td>
        </tr>`;
      SMSUI.showToast(err.message || "Failed to fetch student list.", "danger");
    } finally {
      if (loadingEl) loadingEl.classList.add("d-none");
    }
  }

  function renderPagination(pagination) {
    const container = document.getElementById("studentsPagination");
    if (!container) return;

    if (!pagination || pagination.pages <= 1) {
      container.innerHTML = "";
      return;
    }

    const items = [];
    items.push(`
      <li class="page-item ${!pagination.has_prev ? "disabled" : ""}">
        <button class="page-link" data-page="${pagination.page - 1}" ${!pagination.has_prev ? "disabled" : ""}>Previous</button>
      </li>
    `);

    for (let p = 1; p <= pagination.pages; p++) {
      items.push(`
        <li class="page-item ${p === pagination.page ? "active" : ""}">
          <button class="page-link" data-page="${p}">${p}</button>
        </li>
      `);
    }

    items.push(`
      <li class="page-item ${!pagination.has_next ? "disabled" : ""}">
        <button class="page-link" data-page="${pagination.page + 1}" ${!pagination.has_next ? "disabled" : ""}>Next</button>
      </li>
    `);

    container.innerHTML = items.join("");
  }

  async function handleDeleteClick(btn) {
    const { SMSApi, SMSUI } = window;
    const id = btn.getAttribute("data-id");
    const name = btn.getAttribute("data-name");
    const sid = btn.getAttribute("data-sid");

    const confirmed = await SMSUI.confirmAction({
      title: "Delete Student Record",
      message: `Are you sure you want to permanently delete ${name} (${sid})? This action cannot be undone.`,
      confirmText: "Delete Student",
    });
    if (!confirmed) return;

    try {
      const res = await SMSApi.del(`/api/students/${id}`);
      SMSUI.showToast(res.message || "Student deleted.", "success");
      loadStudents();
    } catch (err) {
      SMSUI.showToast(err.message || "Failed to delete student.", "danger");
    }
  }

  function resetFilters() {
    document.getElementById("searchInput").value = "";
    document.getElementById("departmentFilter").value = "";
    document.getElementById("courseFilter").value = "";
    document.getElementById("semesterFilter").value = "";
    document.getElementById("statusFilter").value = "";
    document.getElementById("sortBySelect").value = "created_at";
    document.getElementById("sortOrderSelect").value = "desc";
    state.page = 1;
    loadStudents();
  }

  document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("searchInput");
    const filterIds = [
      "departmentFilter",
      "courseFilter",
      "semesterFilter",
      "statusFilter",
      "sortBySelect",
      "sortOrderSelect",
    ];

    searchInput.addEventListener("input", () => {
      clearTimeout(state.debounceTimer);
      state.debounceTimer = setTimeout(() => {
        state.page = 1;
        loadStudents();
      }, 280);
    });

    filterIds.forEach((id) => {
      document.getElementById(id).addEventListener("change", () => {
        state.page = 1;
        loadStudents();
      });
    });

    document.getElementById("resetFiltersBtn").addEventListener("click", resetFilters);

    document.getElementById("studentsPagination").addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-page]");
      if (!btn || btn.disabled) return;
      state.page = Number(btn.getAttribute("data-page"));
      loadStudents();
    });

    document.getElementById("studentsTableBody").addEventListener("click", (e) => {
      const btn = e.target.closest(".js-delete-student");
      if (btn) handleDeleteClick(btn);
    });

    loadStudents();
  });
})(window, document);
