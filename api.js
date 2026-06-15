/* ══════════════════════════════════════
   API.JS — Frontend API Client
   Semua komunikasi ke backend ada di sini
══════════════════════════════════════ */

const API_BASE = "http://localhost:5000/api";

/* ── Helper: ambil token dari localStorage ── */
function getToken() {
  return localStorage.getItem("token") || "";
}

/* ── Helper: simpan token & username setelah login ── */
function saveSession(token, username) {
  localStorage.setItem("token", token);
  localStorage.setItem("username", username);
}

/* ── Helper: hapus sesi (logout) ── */
function clearSession() {
  localStorage.removeItem("token");
  localStorage.removeItem("username");
}

/* ── Helper: redirect jika belum login ── */
function requireAuth() {
  if (!getToken()) {
    window.location.href = "/signin.html";
  }
}

/* ── Helper: fetch dengan auth header ── */
async function apiFetch(path, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (getToken()) headers["Authorization"] = `Bearer ${getToken()}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const data = await res.json();
  return { ok: res.ok, status: res.status, data };
}

/* ══════════════════════════════════════
   AUTH
══════════════════════════════════════ */

/* Sign Up */
async function apiSignup({ username, email, password, confirm }) {
  return apiFetch("/auth/signup", {
    method: "POST",
    body: JSON.stringify({ username, email, password, confirm }),
  });
}

/* Sign In */
async function apiSignin({ username, password }) {
  return apiFetch("/auth/signin", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
}

/* ══════════════════════════════════════
   PROFILE
══════════════════════════════════════ */

/* Ambil profil user yang sedang login */
async function apiGetProfile() {
  return apiFetch("/profile");
}

/* Update bio, display name, social links */
async function apiUpdateProfile({ display_name, bio, instagram_url, linkedin_url, github_url }) {
  return apiFetch("/profile", {
    method: "PUT",
    body: JSON.stringify({ display_name, bio, instagram_url, linkedin_url, github_url }),
  });
}

/* Upload foto profil (FormData) */
async function apiUploadAvatar(file) {
  const formData = new FormData();
  formData.append("avatar", file);

  const res = await fetch(`${API_BASE}/profile/avatar`, {
    method: "POST",
    headers: { Authorization: `Bearer ${getToken()}` },
    body: formData,
  });
  const data = await res.json();
  return { ok: res.ok, data };
}

/* ══════════════════════════════════════
   PROJECTS
══════════════════════════════════════ */

async function apiGetProjects() {
  return apiFetch("/projects");
}

async function apiCreateProject({ title, description = "", emoji = "🎨", color = "c" }) {
  return apiFetch("/projects", {
    method: "POST",
    body: JSON.stringify({ title, description, emoji, color }),
  });
}

async function apiUpdateProject(id, { title, description, emoji, color }) {
  return apiFetch(`/projects/${id}`, {
    method: "PUT",
    body: JSON.stringify({ title, description, emoji, color }),
  });
}

async function apiDeleteProject(id) {
  return apiFetch(`/projects/${id}`, { method: "DELETE" });
}

/* ══════════════════════════════════════
   COMMUNITIES
══════════════════════════════════════ */

async function apiGetCommunities() {
  return apiFetch("/communities");
}

async function apiJoinCommunity(id) {
  return apiFetch(`/communities/${id}/join`, { method: "POST" });
}

async function apiLeaveCommunity(id) {
  return apiFetch(`/communities/${id}/leave`, { method: "DELETE" });
}

/* ══════════════════════════════════════
   UI HELPER
══════════════════════════════════════ */

/* Tampilkan pesan error/sukses di dalam elemen */
function showMsg(elId, msg, isError = true) {
  const el = document.getElementById(elId);
  if (!el) return;
  el.textContent = msg;
  el.style.color = isError ? "#E8614A" : "#3DBDBC";
  el.style.display = "block";
}