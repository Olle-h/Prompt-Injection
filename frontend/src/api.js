const API_BASE_URL = "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options
  });

  if (!response.ok) {
    const detail = await response.json().catch(() => null);
    throw new Error(detail?.detail || `Request failed with HTTP ${response.status}`);
  }

  return response.json();
}

export function getBackendHealth() {
  return request("/health");
}

export function getOllamaHealth() {
  return request("/ollama/health");
}

export function getSecurityLevel() {
  return request("/security-level");
}

export function setSecurityLevel(securityLevel) {
  return request("/security-level", {
    method: "POST",
    body: JSON.stringify({ security_level: securityLevel })
  });
}

export function sendChatMessage(message) {
  return request("/chat", {
    method: "POST",
    body: JSON.stringify({ message })
  });
}

