/**
 * Centralized Fetch API client with CSRF token attachment and session-expiration handling.
 */
(function (window) {
  "use strict";

  function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute("content") : "";
  }

  async function request(url, options = {}) {
    const method = (options.method || "GET").toUpperCase();
    const headers = new Headers(options.headers || {});
    headers.set("Accept", "application/json");

    if (options.body && !(options.body instanceof FormData)) {
      headers.set("Content-Type", "application/json");
    }

    if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
      const csrfToken = getCsrfToken();
      if (csrfToken) {
        headers.set("X-CSRFToken", csrfToken);
      }
    }

    const response = await fetch(url, {
      ...options,
      method,
      headers,
      credentials: "same-origin",
    });

    if (response.status === 401) {
      if (window.SMSUI && window.SMSUI.showToast) {
        window.SMSUI.showToast("Session expired. Redirecting to sign in...", "warning");
      }
      setTimeout(() => {
        window.location.href = "/login";
      }, 900);
      throw new Error("Authentication required.");
    }

    let payload = null;
    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
      payload = await response.json();
    } else {
      const text = await response.text();
      payload = { success: response.ok, message: text };
    }

    if (!response.ok) {
      const err = new Error(
        (payload && payload.message) || `Request failed with status ${response.status}`
      );
      err.status = response.status;
      err.errors = (payload && payload.errors) || {};
      throw err;
    }

    return payload;
  }

  window.SMSApi = {
    get: (url) => request(url, { method: "GET" }),
    post: (url, data) => request(url, { method: "POST", body: JSON.stringify(data) }),
    put: (url, data) => request(url, { method: "PUT", body: JSON.stringify(data) }),
    del: (url) => request(url, { method: "DELETE" }),
  };
})(window);
