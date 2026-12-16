/* Shared auth helpers for register / login / logout */

async function api(url, options = {}) {
  const opts = {
    credentials: "include",
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  };
  const res = await fetch(url, opts);
  let data = {};
  try {
    data = await res.json();
  } catch (_) {
    data = {};
  }
  if (!res.ok) {
    const err = new Error(data.error || `Request failed (${res.status})`);
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

function showAlert(el, message, type = "danger") {
  if (!el) return;
  el.className = `alert alert-${type}`;
  el.textContent = message;
  el.classList.remove("d-none");
}

function hideAlert(el) {
  if (!el) return;
  el.classList.add("d-none");
  el.textContent = "";
}

async function logout() {
  try {
    await api("/api/auth/logout", { method: "POST", body: "{}" });
  } catch (_) {
    // still redirect
  }
  window.location.href = "/login.html";
}

async function requireAuthOrRedirect() {
  try {
    const profile = await api("/api/patient/profile");
    return profile;
  } catch (err) {
    if (err.status === 401) {
      window.location.href = "/login.html";
    }
    throw err;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const loginForm = document.getElementById("login-form");
  const registerForm = document.getElementById("register-form");
  const alertBox = document.getElementById("auth-alert");

  if (loginForm) {
    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      hideAlert(alertBox);
      const email = document.getElementById("email").value.trim();
      const password = document.getElementById("password").value;
      try {
        await api("/api/auth/login", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });
        window.location.href = "/dashboard.html";
      } catch (err) {
        showAlert(alertBox, err.message);
      }
    });
  }

  if (registerForm) {
    registerForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      hideAlert(alertBox);
      const payload = {
        full_name: document.getElementById("full_name").value.trim(),
        email: document.getElementById("email").value.trim(),
        password: document.getElementById("password").value,
        date_of_birth: document.getElementById("date_of_birth").value || null,
        gender: document.getElementById("gender").value || null,
        phone: document.getElementById("phone").value.trim() || null,
      };
      try {
        await api("/api/auth/register", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        window.location.href = "/dashboard.html";
      } catch (err) {
        showAlert(alertBox, err.message);
      }
    });
  }

  document.querySelectorAll("[data-logout]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      logout();
    });
  });
});
