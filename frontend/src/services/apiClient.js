import axios from "axios";

/**
 * Shared Axios instance for all REST calls to the SentinelAI backend.
 * Base URL defaults to the Vite dev proxy (`/api` -> http://localhost:8000),
 * so no CORS configuration is needed during local development.
 */
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error?.response?.data?.detail || error?.message || "Request failed";
    console.error("API request failed:", message);
    return Promise.reject(new Error(message));
  }
);

export default apiClient;
