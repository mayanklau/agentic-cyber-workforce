import React, { useState } from "react";
import {
  AlertTriangle,
  Search,
  Filter,
  Clock,
  ChevronRight,
  Shield,
  CheckCircle,
  XCircle,
  Eye,
} from "lucide-react";
import { StatusBadge } from "../components/MetricCard";
import { WORKFORCE_TYPES } from "../utils/constants";

const TITLES = [
  "Sensitive PII detected in outbound Slack message",
  "SQL injection attempt on /api/v2/payments endpoint",
  "CVE-2024-21762 actively exploited on web-server-01",
  "S3 bucket acme-analytics-prod is publicly accessible",
  "Cobalt Strike beacon C2 communication detected",
  "Lateral movement from dev-server-01 to db-server-01",
  "Hardcoded AWS keys committed to main branch",
  "Excessive failed login attempts from 185.220.101.42",
  "Unencrypted database backup uploaded to public repo",
  "Privilege escalation via misconfigured IAM role",
  "DNS tunneling detected from ec2-worker-01",
  "Unauthorized data transfer to external USB device",
];

const generateIncidents = () =>
  TITLES.map((title, i) => {
    const types = Object.keys(WORKFORCE_TYPES);
    const sevs = ["critical", "high", "medium", "low"];
    const statuses = ["open", "investigating", "resolved"];
    return {
      id: `INC-${2000 + i}`,
      title,
      workforce: types[i % types.length],
      severity: sevs[i % sevs.length],
      status: statuses[i % statuses.length],
      assignedAgent: WORKFORCE_TYPES[types[i % types.length]].agents[0],
      createdAt: new Date(Date.now() - Math.random() * 86400000 * 3).toISOString(),
      actionsCount: Math.floor(Math.random() * 15) + 1,
      confidence: 0.7 + Math.random() * 0.25,
      description: `Automated detection by ${WORKFORCE_TYPES[types[i % types.length]].short} workforce. Initial triage completed with ${Math.floor(Math.random() * 5) + 1} related indicators identified.`,
    };
  });

export default function Incidents() {
  const [incidents] = useState(generateIncidents);
  const [search, setSearch] = useState("");
  const [filterSev, setFilterSev] = useState("all");
  const [filterStatus, setFilterStatus] = useState("all");
  const [selected, setSelected] = useState(null);

  const filtered = incidents.filter((inc) => {
    if (filterSev !== "all" && inc.severity !== filterSev) return false;
    if (filterStatus !== "all" && inc.status !== filterStatus) return false;
    if (search && !inc.title.toLowerCase().includes(search.toLowerCase()) && !inc.id.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  const detail = selected ? incidents.find((i) => i.id === selected) : null;

  const sevCounts = { critical: 0, high: 0, medium: 0, low: 0 };
  incidents.forEach((i) => sevCounts[i.severity]++);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Incidents</h1>
        <p className="text-sm text-slate-500 mt-1">Security incidents detected and managed by agent workforces</p>
      </div>

      {/* Severity Summary */}
      <div className="grid grid-cols-4 gap-3">
        {Object.entries(sevCounts).map(([sev, count]) => (
          <div key={sev} className="card text-center">
            <StatusBadge status={sev} />
            <p className="text-2xl font-bold text-white mt-2">{count}</p>
          </div>
        ))}
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3">
        <div className="relative flex-1 max-w-xs">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            placeholder="Search incidents..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2 bg-slate-900 border border-slate-800 rounded-lg text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-cyber-500/50"
          />
        </div>
        <select value={filterSev} onChange={(e) => setFilterSev(e.target.value)} className="bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-300 focus:outline-none">
          <option value="all">All Severity</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
        <select value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)} className="bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-300 focus:outline-none">
          <option value="all">All Status</option>
          <option value="open">Open</option>
          <option value="investigating">Investigating</option>
          <option value="resolved">Resolved</option>
        </select>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Incident List */}
        <div className="lg:col-span-2 space-y-2 max-h-[600px] overflow-y-auto pr-1">
          {filtered.map((inc) => (
            <div
              key={inc.id}
              onClick={() => setSelected(inc.id)}
              className={`flex items-center justify-between p-4 rounded-xl border cursor-pointer transition-all ${
                selected === inc.id
                  ? "bg-slate-800/60 border-cyber-500/40"
                  : "bg-slate-900/60 border-slate-800 hover:border-slate-700"
              }`}
            >
              <div className="flex items-start gap-3 flex-1 min-w-0">
                <AlertTriangle
                  size={16}
                  className={`mt-0.5 ${
                    inc.severity === "critical" ? "text-red-400" : inc.severity === "high" ? "text-orange-400" : inc.severity === "medium" ? "text-yellow-400" : "text-green-400"
                  }`}
                />
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-slate-500 font-mono">{inc.id}</span>
                    <StatusBadge status={inc.severity} />
                  </div>
                  <p className="text-sm text-slate-200 mt-1 truncate">{inc.title}</p>
                  <div className="flex items-center gap-3 mt-1.5 text-[10px] text-slate-500">
                    <span>{WORKFORCE_TYPES[inc.workforce]?.short}</span>
                    <span>· {inc.assignedAgent}</span>
                    <span>· {new Date(inc.createdAt).toLocaleString()}</span>
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <StatusBadge status={inc.status} />
                <ChevronRight size={14} className="text-slate-600" />
              </div>
            </div>
          ))}
        </div>

        {/* Detail Panel */}
        <div className="card">
          {detail ? (
            <div className="space-y-4">
              <div>
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-xs text-slate-500 font-mono">{detail.id}</span>
                  <StatusBadge status={detail.severity} />
                  <StatusBadge status={detail.status} />
                </div>
                <h3 className="text-sm font-semibold text-white">{detail.title}</h3>
                <p className="text-xs text-slate-400 mt-2">{detail.description}</p>
              </div>

              <div className="space-y-2 pt-3 border-t border-slate-800">
                {[
                  { label: "Workforce", value: WORKFORCE_TYPES[detail.workforce]?.label },
                  { label: "Assigned Agent", value: detail.assignedAgent },
                  { label: "Actions Taken", value: detail.actionsCount },
                  { label: "Confidence", value: `${(detail.confidence * 100).toFixed(1)}%` },
                  { label: "Created", value: new Date(detail.createdAt).toLocaleString() },
                ].map(({ label, value }) => (
                  <div key={label} className="flex justify-between text-sm">
                    <span className="text-slate-400">{label}</span>
                    <span className="text-white">{value}</span>
                  </div>
                ))}
              </div>

              <div className="pt-3 border-t border-slate-800">
                <p className="text-xs text-slate-500 uppercase tracking-wider mb-2">Agent Timeline</p>
                <div className="space-y-2">
                  {[
                    { action: "Alert received and ingested", time: "0s", icon: Eye },
                    { action: "Initial triage and classification", time: "1.2s", icon: Filter },
                    { action: "Context enrichment from knowledge graph", time: "2.8s", icon: Shield },
                    { action: detail.status === "resolved" ? "Automated remediation applied" : "Investigation in progress", time: "4.1s", icon: detail.status === "resolved" ? CheckCircle : Clock },
                  ].map(({ action, time, icon: MIcon }, i) => (
                    <div key={i} className="flex items-start gap-2">
                      <MIcon size={12} className="text-cyber-400 mt-0.5" />
                      <div>
                        <p className="text-xs text-slate-300">{action}</p>
                        <p className="text-[10px] text-slate-600">{time}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-12">
              <AlertTriangle size={40} className="text-slate-700 mb-3" />
              <p className="text-sm text-slate-500">Select an incident</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
