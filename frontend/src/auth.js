export function saveSession(data) {
  localStorage.setItem("access_token", data.access_token);
  localStorage.setItem("role", data.role);
  localStorage.setItem("username", data.username || "");
}

export function logout() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("role");
  localStorage.removeItem("username");
}

export function getRole() {
  return localStorage.getItem("role");
}

export function isLoggedIn() {
  return Boolean(localStorage.getItem("access_token"));
}