import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import Workforces from "./pages/Workforces";
import Agents from "./pages/Agents";
import Incidents from "./pages/Incidents";
import Billing from "./pages/Billing";
import KnowledgeGraph from "./pages/KnowledgeGraph";
import Activity from "./pages/Activity";

function Layout({ children }) {
  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <main className="flex-1 ml-64 p-6 overflow-y-auto">{children}</main>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/workforces" element={<Workforces />} />
          <Route path="/agents" element={<Agents />} />
          <Route path="/incidents" element={<Incidents />} />
          <Route path="/billing" element={<Billing />} />
          <Route path="/knowledge-graph" element={<KnowledgeGraph />} />
          <Route path="/activity" element={<Activity />} />
          <Route
            path="/settings"
            element={
              <div className="space-y-6">
                <h1 className="text-2xl font-bold text-white">Settings</h1>
                <div className="card">
                  <p className="text-sm text-slate-400">
                    Platform configuration, API keys, notification preferences, and team management.
                  </p>
                  <div className="mt-4 space-y-3">
                    {[
                      "Organization: Acme Security Corp",
                      "API Endpoint: http://localhost:8000",
                      "LLM Provider: Anthropic Claude",
                      "Knowledge Graph: Neo4j (demo: in-memory)",
                      "WebSocket: Enabled",
                    ].map((item) => (
                      <div key={item} className="flex items-center justify-between py-2 border-b border-slate-800 text-sm">
                        <span className="text-slate-300">{item.split(": ")[0]}</span>
                        <span className="text-slate-500">{item.split(": ")[1]}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            }
          />
          <Route
            path="*"
            element={
              <div className="flex items-center justify-center h-96">
                <div className="text-center">
                  <p className="text-6xl font-bold text-slate-800">404</p>
                  <p className="text-slate-500 mt-2">Page not found</p>
                </div>
              </div>
            }
          />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}
