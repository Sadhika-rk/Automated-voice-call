/**
 * api/client.js
 * -------------
 * Axios instance configured for the Member 4 backend.
 * All API calls in the frontend go through this file.
 */
import axios from "axios";

const API_BASE = "http://localhost:8003/api/v1";

const client = axios.create({
  baseURL: API_BASE,
  headers: { "Content-Type": "application/json" },
});

// Attach JWT token to every request if logged in
client.interceptors.request.use((config) => {
  const token = localStorage.getItem("admin_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ----------------------------------------------------------------
// Auth
// ----------------------------------------------------------------
export const login = (email, password) =>
  client.post("/auth/login", { email, password });

// ----------------------------------------------------------------
// Dashboard
// ----------------------------------------------------------------
export const getDashboardStats = () =>
  client.get("/dashboard/stats");

export const getDailyChart = () =>
  client.get("/dashboard/daily-chart");

export const getRecentCalls = () =>
  client.get("/dashboard/recent-calls");

// ----------------------------------------------------------------
// Calls
// ----------------------------------------------------------------
export const getCallHistory = (params = {}) =>
  client.get("/calls/history", { params });

export const getTranscript = (callId) =>
  client.get(`/calls/${callId}/transcript`);

export const updateCallStatus = (callId, data) =>
  client.patch(`/calls/${callId}/status`, data);

export default client;
