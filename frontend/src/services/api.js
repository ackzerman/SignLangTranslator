const API_BASE_URL =
  (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/+$/, "");

export class ApiError extends Error {
  constructor(message, status = 0) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export async function checkHealth() {
  const response = await fetch(`${API_BASE_URL}/api/health`, {
    method: "GET",
  });
  if (!response.ok) {
    throw new ApiError("Unable to reach the SignBridge backend.", response.status);
  }
  return response.json();
}

export async function fetchSupportedLanguages() {
  const response = await fetch(`${API_BASE_URL}/api/languages`, {
    method: "GET",
  });
  if (!response.ok) {
    throw new ApiError("Unable to load supported languages.", response.status);
  }
  return response.json();
}

export async function translateVideo(file, targetLanguage = "en", signal) {
  const formData = new FormData();
  formData.append("video", file);
  formData.append("target_language", targetLanguage);

  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/translate`, {
      method: "POST",
      body: formData,
      signal,
    });
  } catch (err) {
    if (err.name === "AbortError") {
      throw err;
    }
    throw new ApiError(
      "Network error: unable to connect to the SignBridge translation server. Please ensure the backend is running.",
      0
    );
  }

  let payload = null;
  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  if (!response.ok) {
    const detail =
      payload?.detail ||
      payload?.message ||
      `Translation request failed (HTTP ${response.status}).`;
    throw new ApiError(detail, response.status);
  }

  return payload;
}
