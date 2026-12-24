/**
 * Reports page controller: loads summary analytics and builds CSV export download URL.
 */
(function (window, document) {
  "use strict";

  async function loadReports() {
    const { SMSApi, SMSUI } = window;
    try {
      const res = await SMSApi.get("/api/reports/students");
      const { summary, department_distribution, semester_distribution } = res.data;

      document.getElementById("repTotalStudents").textContent = summary.total_students;
      document.getElementById("repActiveStudents").textContent = summary.active_students;
      document.getElementById("repInactiveStudents").textContent = summary.inactive_students;
      document.getElementById("repGraduatedStudents").textContent = summary.graduated_students;

      const deptBody = document.getElementById("reportDeptBody");
      if (department_distribution.length === 0) {
        deptBody.innerHTML = '<tr><td colspan="4" class="text-muted text-center">No departments found.</td></tr>';
      } else {
        deptBody.innerHTML = department_distribution
          .map((d) => {
            const pct =
              summary.total_students > 0
                ? ((d.count / summary.total_students) * 100).toFixed(1)
                : "0.0";
            return `
              <tr>
                <td><span class="badge bg-light text-dark border">${SMSUI.escapeHtml(d.code)}</span></td>
                <td>${SMSUI.escapeHtml(d.name)}</td>
                <td class="fw-semibold">${d.count}</td>
                <td>${pct}%</td>
              </tr>
            `;
          })
          .join("");
      }

      const semBody = document.getElementById("reportSemBody");
      semBody.innerHTML = semester_distribution
        .map((s) => {
          const pct =
            summary.total_students > 0
              ? ((s.count / summary.total_students) * 100).toFixed(1)
              : "0.0";
          return `
            <tr>
              <td>${SMSUI.escapeHtml(s.label)}</td>
              <td class="fw-semibold">${s.count}</td>
              <td>${pct}%</td>
            </tr>
          `;
        })
        .join("");
    } catch (err) {
      SMSUI.showToast(err.message || "Failed to load report data.", "danger");
    }
  }

  function exportCsv() {
    const params = new URLSearchParams();
    const deptId = document.getElementById("exportDeptFilter").value;
    const semester = document.getElementById("exportSemFilter").value;
    const status = document.getElementById("exportStatusFilter").value;

    if (deptId) params.set("department_id", deptId);
    if (semester) params.set("semester", semester);
    if (status) params.set("status", status);

    const query = params.toString();
    window.location.href = `/api/reports/students/export${query ? `?${query}` : ""}`;
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("exportCsvBtn").addEventListener("click", exportCsv);
    loadReports();
  });
})(window, document);
