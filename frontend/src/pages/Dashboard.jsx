import React, { useState, useEffect } from "react";
import {
  Shield,
  Users,
  Zap,
  DollarSign,
  TrendingUp,
  AlertTriangle,
  CheckCircle,
  Clock,
} from "lucide-react";
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { MetricCard, StatusBadge, LoadingSpinner } from "../components/MetricCard";
import { WORKFORCE_TYPES, formatCurrency, formatPercent, getWorkforceColor } from "../utils/constants";

// Demo data generators
const generateActivityData = () => {
  const hours = [];
  for (let i = 23; i >= 0; i--) {
    const h = new Date();
    h.setHours(h.getHours() - i);
    hours.push({
      time: h.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      actions: Math.floor(Math.random() * 120) + 30,
      escalations: Math.floor(Math.random() * 8),
      incidents: Math.floor(Math.random() * 15) + 2,
    });
  }
  return hours;
};

const generateWorkforceBreakdown = () =>
  Object.entries(WORKFORCE_TYPES).map(([key, wf]) => ({
    name: wf.short,
    agents: wf.agents.length,
    actions: Math.floor(Math.random() * 500) + 100,
    successRate: 0.85 + Math.random() * 0.12,
    color: getWorkforceColor(key),
  }));

const generateRecentIncidents = () => {
  const types = ["dlp", "appsec", "vm", "cspm", "edr", "xdr"];
  const severities = ["critical", "high", "medium", "low"];
  const statuses = ["investigating", "resolved", "open"];
  const titles = [
    "Sensitive data exfiltration attempt detected",
    "SQL Injection in payment API endpoint",
    "Critical CVE-2024-21762 on production web servers",
    "S3 bucket public access misconfiguration",
    "Cobalt Strike beacon detected on workstation",
    "Cross-domain lateral movement pattern",
    "PII detected in outbound email attachment",
    "Hardcoded secrets in GitHub repository",
  ];
  return titles.slice(0, 6).map((title, i) => ({
    id: `INC-${1000 + i}`,
    title,
    workforce: types[i % types.length],
    severity: severities[i % severities.length],
    status: statuses[i % statuses.length],
    time: `${Math.floor(Math.random() * 55) + 1}m ago`,
  }));
};

export default function Dashboard() {
  const [activityData] = useState(generateActivityData);
  const [workforceData] = useState(generateWorkforceBreakdown);
  const [incidents] = useState(generateRecentIncidents);

  const totalAgents = workforceData.reduce((s, w) => s + w.agents, 0);
  const totalActions = workforceData.reduce((s, w) => s + w.actions, 0);
  const avgSuccess = workforceData.reduce((s, w) => s + w.successRate, 0) / workforceData.length;
  const monthlySavings = totalAgents * 4200; // avg savings per agent

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Command Center</h1>
        <p className="text-sm text-slate-500 mt-1">
          Real-time overview of your agentic cyber defense workforce
        </p>
      </div>

      {/* Top Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          label="Active Agents"
          value={totalAgents}
          subtitle="Across 6 workforces"
          trend={12}
          icon={Users}
          color="cyber"
        />
        <MetricCard
          label="Actions Today"
          value={totalActions.toLocaleString()}
          subtitle="Avg 2.3s response time"
          trend={8}
          icon={Zap}
          color="purple"
        />
        <MetricCard
          label="Success Rate"
          value={formatPercent(avgSuccess)}
          subtitle="Last 24 hours"
          trend={3}
          icon={CheckCircle}
          color="emerald"
        />
        <MetricCard
          label="Monthly Savings"
          value={formatCurrency(monthlySavings)}
          subtitle={`vs. ${totalAgents * 2} FTE equivalents`}
          trend={15}
          icon={DollarSign}
          color="amber"
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Activity Timeline */}
        <div className="card lg:col-span-2">
          <h3 className="text-sm font-semibold text-slate-300 mb-4">Agent Activity (24h)</h3>
          <ResponsiveContainer width="100%" height={240}>
            <AreaChart data={activityData}>
              <defs>
                <linearGradient id="actGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#2ba3ff" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#2ba3ff" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="time" tick={{ fill: "#64748b", fontSize: 10 }} interval={3} />
              <YAxis tick={{ fill: "#64748b", fontSize: 10 }} />
              <Tooltip
                contentStyle={{ background: "#0f172a", border: "1px solid #334155", borderRadius: 8 }}
                labelStyle={{ color: "#94a3b8" }}
              />
              <Area type="monotone" dataKey="actions" stroke="#2ba3ff" fill="url(#actGrad)" strokeWidth={2} />
              <Area type="monotone" dataKey="incidents" stroke="#f97316" fill="none" strokeWidth={1.5} strokeDasharray="4 4" />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Workforce Breakdown */}
        <div className="card">
          <h3 className="text-sm font-semibold text-slate-300 mb-4">Workforce Distribution</h3>
          <ResponsiveContainer width="100%" height={240}>
            <PieChart>
              <Pie
                data={workforceData}
                cx="50%"
                cy="50%"
                innerRadius={55}
                outerRadius={80}
                dataKey="actions"
                paddingAngle={3}
              >
                {workforceData.map((entry, i) => (
                  <Cell key={i} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{ background: "#0f172a", border: "1px solid #334155", borderRadius: 8 }}
              />
              <Legend
                verticalAlign="bottom"
                height={36}
                formatter={(val) => <span className="text-xs text-slate-400">{val}</span>}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Workforce Performance + Recent Incidents */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Workforce Performance */}
        <div className="card">
          <h3 className="text-sm font-semibold text-slate-300 mb-4">Workforce Performance</h3>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={workforceData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis type="number" tick={{ fill: "#64748b", fontSize: 10 }} domain={[0, 1]} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
              <YAxis type="category" dataKey="name" tick={{ fill: "#94a3b8", fontSize: 11 }} width={55} />
              <Tooltip
                contentStyle={{ background: "#0f172a", border: "1px solid #334155", borderRadius: 8 }}
                formatter={(v) => `${(v * 100).toFixed(1)}%`}
              />
              <Bar dataKey="successRate" name="Success Rate" radius={[0, 4, 4, 0]}>
                {workforceData.map((entry, i) => (
                  <Cell key={i} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Recent Incidents */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-semibold text-slate-300">Recent Incidents</h3>
            <span className="text-xs text-slate-500">{incidents.length} active</span>
          </div>
          <div className="space-y-3 max-h-[220px] overflow-y-auto pr-1">
            {incidents.map((inc) => (
              <div
                key={inc.id}
                className="flex items-start gap-3 p-2.5 rounded-lg bg-slate-800/40 border border-slate-800 hover:border-slate-700 transition-colors"
              >
                <AlertTriangle
                  size={16}
                  className={
                    inc.severity === "critical"
                      ? "text-red-400 mt-0.5"
                      : inc.severity === "high"
                      ? "text-orange-400 mt-0.5"
                      : "text-yellow-400 mt-0.5"
                  }
                />
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-medium text-slate-200 truncate">{inc.title}</p>
                  <div className="flex items-center gap-2 mt-1">
                    <StatusBadge status={inc.severity} />
                    <span className="text-[10px] text-slate-500">{WORKFORCE_TYPES[inc.workforce]?.short}</span>
                    <span className="text-[10px] text-slate-600">· {inc.time}</span>
                  </div>
                </div>
                <StatusBadge status={inc.status} />
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* ROI Summary Bar */}
      <div className="card bg-gradient-to-r from-cyber-950/50 to-slate-900/80 border-cyber-500/20">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-cyber-500/10 border border-cyber-500/20 flex items-center justify-center">
              <TrendingUp size={24} className="text-cyber-400" />
            </div>
            <div>
              <p className="text-sm font-semibold text-white">Workforce Investment ROI</p>
              <p className="text-xs text-slate-400 mt-0.5">
                {totalAgents} agents replacing {totalAgents * 2} human operator positions
              </p>
            </div>
          </div>
          <div className="text-right">
            <p className="text-2xl font-bold text-gradient">
              {formatCurrency(monthlySavings * 12)}
              <span className="text-sm text-slate-500 font-normal">/yr</span>
            </p>
            <p className="text-xs text-emerald-400 mt-0.5">↑ 340% ROI vs traditional staffing</p>
          </div>
        </div>
      </div>
    </div>
  );
}
