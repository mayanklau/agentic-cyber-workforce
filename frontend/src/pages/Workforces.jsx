import React, { useState } from "react";
import {
  Shield,
  Code,
  Bug,
  Cloud,
  Monitor,
  Network,
  ChevronRight,
  Play,
  Square,
  Users,
  Zap,
  CheckCircle,
} from "lucide-react";
import { StatusBadge } from "../components/MetricCard";
import { WORKFORCE_TYPES, formatCurrency, formatPercent } from "../utils/constants";

const ICONS = { Shield, Code, Bug, Cloud, Monitor, Network };

const generateWorkforceState = () =>
  Object.entries(WORKFORCE_TYPES).map(([key, wf]) => ({
    id: key,
    ...wf,
    deployed: Math.random() > 0.2,
    activeAgents: wf.agents.length,
    actionsToday: Math.floor(Math.random() * 400) + 50,
    successRate: 0.87 + Math.random() * 0.1,
    avgResponseTime: (Math.random() * 3 + 0.5).toFixed(1),
    incidents24h: Math.floor(Math.random() * 20) + 1,
    escalations: Math.floor(Math.random() * 5),
  }));

export default function Workforces() {
  const [workforces, setWorkforces] = useState(generateWorkforceState);
  const [selected, setSelected] = useState(null);

  const toggleDeploy = (id) => {
    setWorkforces((prev) =>
      prev.map((w) => (w.id === id ? { ...w, deployed: !w.deployed } : w))
    );
  };

  const detail = selected ? workforces.find((w) => w.id === selected) : null;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Security Workforces</h1>
        <p className="text-sm text-slate-500 mt-1">
          Deploy and manage AI agent workforces across security domains
        </p>
      </div>

      {/* Summary Bar */}
      <div className="grid grid-cols-3 gap-4">
        <div className="card text-center">
          <p className="text-xs text-slate-500 uppercase tracking-wider">Deployed</p>
          <p className="text-2xl font-bold text-emerald-400 mt-1">
            {workforces.filter((w) => w.deployed).length}/{workforces.length}
          </p>
        </div>
        <div className="card text-center">
          <p className="text-xs text-slate-500 uppercase tracking-wider">Total Agents</p>
          <p className="text-2xl font-bold text-cyber-400 mt-1">
            {workforces.filter((w) => w.deployed).reduce((s, w) => s + w.activeAgents, 0)}
          </p>
        </div>
        <div className="card text-center">
          <p className="text-xs text-slate-500 uppercase tracking-wider">Monthly Cost</p>
          <p className="text-2xl font-bold text-amber-400 mt-1">
            {formatCurrency(
              workforces
                .filter((w) => w.deployed)
                .reduce((s, w) => s + w.basePrice * w.activeAgents, 0)
            )}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Workforce Cards */}
        <div className="lg:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-4">
          {workforces.map((wf) => {
            const Icon = ICONS[wf.icon] || Shield;
            return (
              <div
                key={wf.id}
                onClick={() => setSelected(wf.id)}
                className={`card-hover cursor-pointer ${
                  selected === wf.id ? "border-cyber-500/50 shadow-lg shadow-cyber-500/10" : ""
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-3">
                    <div
                      className="w-10 h-10 rounded-lg flex items-center justify-center"
                      style={{ backgroundColor: `${wf.color === "blue" ? "#3b82f6" : wf.color === "purple" ? "#a855f7" : wf.color === "orange" ? "#f97316" : wf.color === "cyan" ? "#06b6d4" : wf.color === "red" ? "#ef4444" : "#10b981"}20` }}
                    >
                      <Icon size={20} style={{ color: wf.color === "blue" ? "#3b82f6" : wf.color === "purple" ? "#a855f7" : wf.color === "orange" ? "#f97316" : wf.color === "cyan" ? "#06b6d4" : wf.color === "red" ? "#ef4444" : "#10b981" }} />
                    </div>
                    <div>
                      <h3 className="text-sm font-semibold text-white">{wf.short}</h3>
                      <p className="text-[10px] text-slate-500">{wf.label}</p>
                    </div>
                  </div>
                  <StatusBadge status={wf.deployed ? "deployed" : "undeployed"} />
                </div>

                <p className="text-xs text-slate-400 mt-3 line-clamp-2">{wf.description}</p>

                <div className="grid grid-cols-3 gap-2 mt-4">
                  <div className="text-center">
                    <p className="text-lg font-bold text-white">{wf.activeAgents}</p>
                    <p className="text-[10px] text-slate-500">Agents</p>
                  </div>
                  <div className="text-center">
                    <p className="text-lg font-bold text-white">{wf.actionsToday}</p>
                    <p className="text-[10px] text-slate-500">Actions/day</p>
                  </div>
                  <div className="text-center">
                    <p className="text-lg font-bold text-emerald-400">{formatPercent(wf.successRate)}</p>
                    <p className="text-[10px] text-slate-500">Success</p>
                  </div>
                </div>

                <div className="flex items-center justify-between mt-4 pt-3 border-t border-slate-800">
                  <span className="text-xs text-slate-500">
                    {formatCurrency(wf.basePrice)}/agent/mo
                  </span>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      toggleDeploy(wf.id);
                    }}
                    className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                      wf.deployed
                        ? "bg-red-500/10 text-red-400 hover:bg-red-500/20 border border-red-500/20"
                        : "bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500/20 border border-emerald-500/20"
                    }`}
                  >
                    {wf.deployed ? (
                      <>
                        <Square size={12} /> Undeploy
                      </>
                    ) : (
                      <>
                        <Play size={12} /> Deploy
                      </>
                    )}
                  </button>
                </div>
              </div>
            );
          })}
        </div>

        {/* Detail Panel */}
        <div className="card">
          {detail ? (
            <div>
              <h3 className="text-lg font-semibold text-white">{detail.label}</h3>
              <p className="text-xs text-slate-400 mt-1">{detail.description}</p>

              <div className="mt-5 space-y-4">
                <div>
                  <p className="text-xs text-slate-500 uppercase tracking-wider mb-2">Agent Roster</p>
                  <div className="space-y-2">
                    {detail.agents.map((agent, i) => (
                      <div
                        key={agent}
                        className="flex items-center justify-between p-2.5 rounded-lg bg-slate-800/40 border border-slate-800"
                      >
                        <div className="flex items-center gap-2">
                          <div className={`status-dot ${detail.deployed ? "status-dot-active" : "status-dot-idle"}`} />
                          <span className="text-sm text-slate-200">{agent}</span>
                        </div>
                        <ChevronRight size={14} className="text-slate-600" />
                      </div>
                    ))}
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-800">
                  <p className="text-xs text-slate-500 uppercase tracking-wider mb-3">Live Metrics</p>
                  <div className="space-y-2">
                    {[
                      { label: "Actions Today", value: detail.actionsToday, icon: Zap },
                      { label: "Success Rate", value: formatPercent(detail.successRate), icon: CheckCircle },
                      { label: "Avg Response", value: `${detail.avgResponseTime}s`, icon: Monitor },
                      { label: "Incidents (24h)", value: detail.incidents24h, icon: Shield },
                      { label: "Escalations", value: detail.escalations, icon: Users },
                    ].map(({ label, value, icon: MIcon }) => (
                      <div key={label} className="flex items-center justify-between text-sm">
                        <span className="flex items-center gap-2 text-slate-400">
                          <MIcon size={14} /> {label}
                        </span>
                        <span className="text-white font-medium">{value}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-800">
                  <p className="text-xs text-slate-500 uppercase tracking-wider mb-2">Billing</p>
                  <div className="flex justify-between text-sm">
                    <span className="text-slate-400">Per-Agent Cost</span>
                    <span className="text-white">{formatCurrency(detail.basePrice)}/mo</span>
                  </div>
                  <div className="flex justify-between text-sm mt-1">
                    <span className="text-slate-400">Workforce Total</span>
                    <span className="text-cyber-400 font-medium">
                      {formatCurrency(detail.basePrice * detail.activeAgents)}/mo
                    </span>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-full py-12 text-center">
              <Shield size={40} className="text-slate-700 mb-3" />
              <p className="text-sm text-slate-500">Select a workforce to view details</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
