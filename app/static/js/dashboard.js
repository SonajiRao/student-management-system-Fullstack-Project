/**
 * Dashboard page controller: fetches live database statistics and renders widgets.
 */
(function (window, document) {
  "use strict";

  async function loadDashboard() {
    const { SMSApi, SMSUI } = window;
    const loadingEl = document.getElementById("dashboardLoading");
    const errorEl = document.getElementById("dashboardError");

    try {
      if (loadingEl) loadingEl.classList.remove("d-none");
      if (errorEl) errorEl.classList.add("d-none");

      const res = await SMSApi.get("/api/dashboard/statistics");
      const data = res.data;
      const summary = data.summary;

      document.getElementById("statTotalStudents").textContent = summary.total_students;
      document.getElementById("statActiveStudents").textContent = summary.active_students;
      document.getElementById("statInactiveStudents").textContent = summary.inactive_students;
      document.getElementById("statTotalDepartments").textContent = summary.total_departments;

      const extraSummary = document.getElementById("dashboardExtraCounts");
      if (extraSummary) {
        extraSummary.textContent =
          `${summary.total_courses} Courses • ${summary.graduated_students} Graduated`;
      }

      renderDistribution(
        "deptDistributionList",
        data.department_distribution,
        summary.total_students,
        (item) => `${item.name} (${item.code})`
      );

      renderDistribution(
        "semesterDistributionList",
        data.semester_distribution,
        summary.total_students,
        (item) => item.label
      );

      renderRecentStudents(data.recent_students);
      renderRecentActivities(data.recent_activities);
    } catch (err) {
      if (errorEl) {
        errorEl.textContent = err.message || "Failed to load dashboard statistics.";
        errorEl.classList.remove("d-none");
      }
      SMSUI.showToast(err.message || "Unable to fetch dashboard data.", "danger");
    } finally {
      if (loadingEl) loadingEl.classList.add("d-none");
    }
  }

  function renderDistribution(containerId, items, total, labelFn) {
    const container = document.getElementById(containerId);
    if (!container) return;

    if (!items || items.length === 0) {
      container.innerHTML = '<p class="text-muted mb-0 small">No records available.</p>';
      return;
    }

    const maxCount = Math.max(...items.map((x) => x.count), 1);
    container.innerHTML = items
      .map((item) => {
        const pct = total > 0 ? Math.round((item.count / total) * 100) : 0;
        const barWidth = item.count > 0 ? Math.max(Math.round((item.count / maxCount) * 100), 6) : 0;
        return `
          <div class="dist-row">
            <div class="d-flex justify-content-between align-items-center mb-1 small">
              <span class="fw-medium">${window.SMSUI.escapeHtml(labelFn(item))}</span>
              <span class="text-muted">${item.count} (${pct}%)</span>
            </div>
            <div class="dist-bar-track">
              <div class="dist-bar-fill" style="width: ${barWidth}%;"></div>
            </div>
          </div>
        `;
      })
      .join("");
  }

  function renderRecentStudents(students) {
    const tbody = document.getElementById("recentStudentsBody");
    if (!tbody) return;

    if (!students || students.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="5" class="text-center text-muted py-4">No students registered yet.</td>
        </tr>`;
      return;
    }

    tbody.innerHTML = students
      .map(
        (s) => `
        <tr>
          <td><span class="fw-semibold text-primary">${window.SMSUI.escapeHtml(s.student_id)}</span></td>
          <td>
            <a href="/students/${s.id}" class="text-decoration-none fw-medium text-dark">
              ${window.SMSUI.escapeHtml(s.full_name)}
            </a>
          </td>
          <td>${window.SMSUI.escapeHtml(s.department_code || s.department_name)}</td>
          <td>Sem ${s.semester}</td>
          <td>${window.SMSUI.statusBadge(s.status)}</td>
        </tr>
      `
      )
      .join("");
  }

  function renderRecentActivities(logs) {
    const list = document.getElementById("recentActivitiesList");
    if (!list) return;

    if (!logs || logs.length === 0) {
      list.innerHTML = '<li class="list-group-item text-muted small py-3">No recent activity logged.</li>';
      return;
    }

    list.innerHTML = logs
      .map((log) => {
        const when = log.created_at ? new Date(log.created_at).toLocaleString() : "";
        return `
          <li class="list-group-item px-0 py-2 border-light">
            <div class="d-flex justify-content-between align-items-start gap-2">
              <div>
                <div class="small fw-medium">${window.SMSUI.escapeHtml(log.description)}</div>
                <div class="text-muted" style="font-size: 0.75rem;">
                  By ${window.SMSUI.escapeHtml(log.admin_name)} • ${window.SMSUI.escapeHtml(log.action)}
                </div>
              </div>
              <span class="text-muted text-nowrap" style="font-size: 0.72rem;">${window.SMSUI.escapeHtml(when)}</span>
            </div>
          </li>
        `;
      })
      .join("");
  }

  document.addEventListener("DOMContentLoaded", () => {
    const refreshBtn = document.getElementById("refreshDashboardBtn");
    if (refreshBtn) {
      refreshBtn.addEventListener("click", loadDashboard);
    }
    loadDashboard();
  });
})(window, document);
