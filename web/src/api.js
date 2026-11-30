// Klien API sederhana: menyimpan token JWT, memperbarui token otomatis bila kadaluarsa.
// Ubah VITE_API_URL di file .env bila backend tidak berada di domain yang sama.
const BASE = import.meta.env.VITE_API_URL || "";

const store = {
  get access() { return localStorage.getItem("hse_access"); },
  get refresh() { return localStorage.getItem("hse_refresh"); },
  set(tokens) {
    if (tokens.access) localStorage.setItem("hse_access", tokens.access);
    if (tokens.refresh) localStorage.setItem("hse_refresh", tokens.refresh);
  },
  clear() {
    ["hse_access", "hse_refresh", "hse_user"].forEach((k) => localStorage.removeItem(k));
  },
};

export class ApiError extends Error {
  constructor(status, data) {
    super(ApiError.message(data) || `Permintaan gagal (${status})`);
    this.status = status;
    this.data = data;
  }
  static message(data) {
    if (!data) return "";
    if (typeof data === "string") return data;
    if (data.detail) return data.detail;
    return Object.entries(data)
      .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(", ") : typeof v === "object" ? JSON.stringify(v) : v}`)
      .join(" | ");
  }
}

async function refreshToken() {
  if (!store.refresh) return false;
  const r = await fetch(`${BASE}/api/auth/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh: store.refresh }),
  });
  if (!r.ok) return false;
  store.set(await r.json());
  return true;
}

export async function api(path, { method = "GET", body, params, retry = true } = {}) {
  const url = new URL(`${BASE}/api${path}`, window.location.origin);
  if (params) Object.entries(params).forEach(([k, v]) => v !== "" && v != null && url.searchParams.set(k, v));

  const isForm = body instanceof FormData;
  const headers = {};
  if (!isForm && body !== undefined) headers["Content-Type"] = "application/json";
  if (store.access) headers.Authorization = `Bearer ${store.access}`;

  const res = await fetch(url, { method, headers, body: isForm ? body : body !== undefined ? JSON.stringify(body) : undefined });

  if (res.status === 401 && retry && (await refreshToken())) {
    return api(path, { method, body, params, retry: false });
  }
  if (res.status === 401) {
    store.clear();
    window.dispatchEvent(new Event("hse:logout"));
  }
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, data);
  return data;
}

export async function login(username, password) {
  const data = await api("/auth/login/", { method: "POST", body: { username, password }, retry: false });
  store.set(data);
  localStorage.setItem("hse_user", JSON.stringify(data.user));
  return data.user;
}

export function logout() {
  store.clear();
}

export function savedUser() {
  try { return JSON.parse(localStorage.getItem("hse_user")); } catch { return null; }
}
