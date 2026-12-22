/**
 * Shared UI utilities: mobile sidebar toggle, toast notifications, confirmation modal,
 * HTML escaping, and form field error helpers.
 */
(function (window, document) {
  "use strict";

  function escapeHtml(value) {
    if (value === null || value === undefined) return "";
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function showToast(message, variant = "success") {
    const container = document.getElementById("toastContainer");
    if (!container) return;

    const bgMap = {
      success: "text-bg-success",
      danger: "text-bg-danger",
      error: "text-bg-danger",
      warning: "text-bg-warning",
      info: "text-bg-primary",
    };

    const toastEl = document.createElement("div");
    toastEl.className = `toast align-items-center ${bgMap[variant] || "text-bg-primary"} border-0`;
    toastEl.setAttribute("role", "alert");
    toastEl.setAttribute("aria-live", "assertive");
    toastEl.setAttribute("aria-atomic", "true");
    toastEl.innerHTML = `
      <div class="d-flex">
        <div class="toast-body">${escapeHtml(message)}</div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
      </div>
    `;
    container.appendChild(toastEl);

    const bsToast = new bootstrap.Toast(toastEl, { delay: 3800 });
    toastEl.addEventListener("hidden.bs.toast", () => toastEl.remove());
    bsToast.show();
  }

  function confirmAction({ title, message, confirmText = "Delete", confirmClass = "btn-danger" }) {
    return new Promise((resolve) => {
      const modalEl = document.getElementById("confirmActionModal");
      if (!modalEl) {
        resolve(window.confirm(message));
        return;
      }

      const titleEl = modalEl.querySelector("[data-confirm-title]");
      const msgEl = modalEl.querySelector("[data-confirm-message]");
      const okBtn = modalEl.querySelector("[data-confirm-ok]");

      titleEl.textContent = title || "Confirm Action";
      msgEl.textContent = message || "Are you sure you want to continue?";
      okBtn.textContent = confirmText;
      okBtn.className = `btn ${confirmClass}`;

      const modal = bootstrap.Modal.getOrCreateInstance(modalEl);
      let settled = false;

      const onConfirm = () => {
        settled = true;
        cleanup();
        modal.hide();
        resolve(true);
      };

      const onHidden = () => {
        if (!settled) {
          cleanup();
          resolve(false);
        }
      };

      function cleanup() {
        okBtn.removeEventListener("click", onConfirm);
        modalEl.removeEventListener("hidden.bs.modal", onHidden);
      }

      okBtn.addEventListener("click", onConfirm);
      modalEl.addEventListener("hidden.bs.modal", onHidden);
      modal.show();
    });
  }

  function clearFormErrors(form) {
    form.querySelectorAll(".is-invalid").forEach((el) => el.classList.remove("is-invalid"));
    form.querySelectorAll(".invalid-feedback").forEach((el) => {
      el.textContent = "";
    });
  }

  function applyFieldErrors(form, errors) {
    if (!errors || typeof errors !== "object") return;
    Object.entries(errors).forEach(([field, msg]) => {
      const input = form.querySelector(`[name="${field}"]`);
      if (input) {
        input.classList.add("is-invalid");
        const feedback = input.parentElement.querySelector(".invalid-feedback");
        if (feedback) {
          feedback.textContent = msg;
        }
      }
    });
  }

  function statusBadge(status) {
    const map = {
      Active: "badge-active",
      Inactive: "badge-inactive",
      Graduated: "badge-graduated",
    };
    const cls = map[status] || "bg-secondary text-white";
    return `<span class="badge-status ${cls}">${escapeHtml(status)}</span>`;
  }

  function initSidebarToggle() {
    const toggleBtn = document.getElementById("sidebarToggleBtn");
    const sidebar = document.getElementById("appSidebar");
    const backdrop = document.getElementById("sidebarBackdrop");
    if (!toggleBtn || !sidebar || !backdrop) return;

    function closeSidebar() {
      sidebar.classList.remove("show");
      backdrop.classList.remove("show");
    }

    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("show");
      backdrop.classList.toggle("show");
    });

    backdrop.addEventListener("click", closeSidebar);
  }

  document.addEventListener("DOMContentLoaded", initSidebarToggle);

  window.SMSUI = {
    escapeHtml,
    showToast,
    confirmAction,
    clearFormErrors,
    applyFieldErrors,
    statusBadge,
  };
})(window, document);
