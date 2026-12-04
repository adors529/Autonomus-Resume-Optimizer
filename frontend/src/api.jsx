export const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export const getToken = () => localStorage.getItem("token");
export const setToken = (t) => localStorage.setItem("token", t);

export function logout() {
  localStorage.removeItem("token");
  window.location.href = "/login"; // change if your login route is different
}

// path = "login" or "signup"
export async function authRequest(path, email, password) {
  const res = await fetch(`${API_URL}/auth/${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Invalid input");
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
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Something went wrong");
  return data;
}