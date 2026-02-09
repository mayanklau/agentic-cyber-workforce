import axios from "axios";

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: `${API_BASE}/api/v1`,
  headers: { "Content-Type": "application/json" },
});

// Attach JWT token if present
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("acw_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem("acw_token");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

// ----- Auth -----
export const login = (email, password) =>
  api.post("/auth/login", { email, password });

export const register = (data) => api.post("/auth/register", data);

// ----- Dashboard -----
export const getDashboard = () => api.get("/dashboard");

// ----- Workforces -----
export const getWorkforces = () => api.get("/workforces");
export const deployWorkforce = (type) =>
  api.post("/workforces/deploy", { workforce_type: type });
export const undeployWorkforce = (id) =>
  api.delete(`/workforces/${id}`);

// ----- Agents -----
export const getAgents = (workforceId) =>
  api.get(`/workforces/${workforceId}/agents`);
export const executeAgent = (agentId, data) =>
  api.post(`/agents/${agentId}/execute`, data);
export const getAgentMetrics = (agentId) =>
  api.get(`/agents/${agentId}/metrics`);

// ----- Incidents -----
export const getIncidents = (params) => api.get("/incidents", { params });
export const getIncident = (id) => api.get(`/incidents/${id}`);
export const createIncident = (data) => api.post("/incidents", data);

// ----- Billing -----
export const getBilling = () => api.get("/billing");

// ----- Knowledge Graph -----
export const getKGStats = () => api.get("/knowledge-graph/stats");
export const queryKG = (queryType, params) =>
  api.post("/knowledge-graph/query", { query_type: queryType, params });

// ----- WebSocket -----
export const createAgentActivityWS = () => {
  const wsBase = API_BASE.replace(/^http/, "ws");
  return new WebSocket(`${wsBase}/ws/agent-activity`);
};

export default api;
