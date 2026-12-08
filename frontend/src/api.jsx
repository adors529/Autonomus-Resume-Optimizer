export const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");

export const getToken = () => localStorage.getItem("token");
export const setToken = (t) => localStorage.setItem("token", t);

export function logout() {
  localStorage.removeItem("token");
  window.location.reload(); // App shows the Login page when there is no token
}

function errorMessage(data, fallback) {
  if (!data) return fallback;
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail) && data.detail[0]?.msg) return data.detail[0].msg;
  return data.message || fallback;
}

// path = "login" or "signup"
export async function authRequest(path, email, password) {
  const res = await fetch(`${API_URL}/auth/${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error(errorMessage(data, "Invalid input"));
  }
  setToken(data.access_token);
}

export async function optimizeResume(formData) {
  const res = await fetch(`${API_URL}/optimize`, {
    method: "POST",
    headers: { Authorization: `Bearer ${getToken()}` }, // no Content-Type for FormData
    body: formData,
  });
  if (res.status === 401 || res.status === 403) {
    logout();
    return;
  }
  const data = await res.json().catch(() => null);
  if (!res.ok || data?.status === "error") {
    throw new Error(errorMessage(data, "Something went wrong"));
  }
  return data;
}
