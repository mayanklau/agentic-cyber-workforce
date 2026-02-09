import React, { useState, useEffect } from "react";
import {
  Activity,
  Zap,
  Shield,
  AlertTriangle,
  CheckCircle,
  ArrowUpRight,
  Clock,
  Pause,
  Play,
} from "lucide-react";
import { StatusBadge } from "../components/MetricCard";
import { WORKFORCE_TYPES, getWorkforceColor } from "../utils/constants";

const ACTION_TEMPLATES = [
  { action: "Triaged DLP alert: PII detected in outbound email", workforce: "dlp", agent: "IncidentTriager", severity: "high", type: "triage" },
  { action: "Created data classification policy for financial docs", workforce: "dlp", agent: "PolicyCreator", severity: "medium", type: "action" },
  { action: "Assessed exploitability of SQL injection finding (CVSS 8.4)", workforce: "appsec", agent: "ExploitabilityAssessor", severity: "high", type: "analysis" },
  { action: "Generated fix guidance for XSS vulnerability in React component", workforce: "appsec", agent: "DeveloperGuide", severity: "medium", type: "action" },
  { action: "Prioritized CVE-2024-21762 — critical, actively exploited", workforce: "vm", agent: "RiskPrioritizer", severity: "critical", type: "triage" },
  { action: "Validated patch deployment for CVE-2024-3400 on web-server-01", workforce: "vm", agent: "PatchValidator", severity: "high", type: "action" },
  { action: "Detected S3 bucket public access misconfiguration", workforce: "cspm", agent: "MisconfigTriager", severity: "critical", type: "triage" },
  { action: "Generated Terraform remediation for IAM role over-privilege", workforce: "cspm", agent: "RemediationGenerator", severity: "high", type: "action" },
  { action: "Analyzed endpoint alert: Cobalt Strike beacon C2 pattern", workforce: "edr", agent: "AlertAnalyzer", severity: "critical", type: "analysis" },
  { action: "Executed threat hunt for lateral movement indicators", workforce: "edr", agent: "ThreatHunter", severity: "high", type: "action" },
  { action: "Correlated signals across EDR + CSPM + DLP domains", workforce: "xdr", agent: "SignalCorrelator", severity: "critical", type: "analysis" },
  { action: "Executed automated containment playbook for compromised host", workforce: "xdr", agent: "ResponseOrchestrator", severity: "critical", type: "action" },
  { action: "Investigated data exfiltration attempt via DNS tunneling", workforce: "dlp", agent: "LeakInvestigator", severity: "critical", type: "analysis" },
  { action: "Escalated finding for human review: ambiguous SAST result", workforce: "appsec", agent: "FindingTriager", severity: "medium", type: "escalation" },
  { action: "Closed vulnerability management loop: rescan confirmed fix", workforce: "vm", agent: "LoopCloser", severity: "low", type: "action" },
  { action: "Verified cloud compliance posture against CIS benchmarks", workforce: "cspm", agent: "ComplianceVerifier", severity: "medium", type: "action" },
  { action: "Collected forensic evidence from isolated endpoint", workforce: "edr", agent: "ForensicAnalyst", severity: "high", type: "analysis" },
  { action: "Built unified investigation timeline for multi-stage attack", workforce: "xdr", agent: "UnifiedInvestigator", severity: "critical", type: "analysis" },
];

const generateEvent = (index) => {
  const template = ACTION_TEMPLATES[index % ACTION_TEMPLATES.length];
  return {
    id: `evt-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
    ...template,
    confidence: 0.75 + Math.random() * 0.22,
    duration: (Math.random() * 3 + 0.3).toFixed(2),
    timestamp: new Date().toISOString(),
    tools: Math.floor(Math.random() * 4) + 1,
  };
};

export default function LiveActivity() {
  const [events, setEvents] = useState([]);
  const [paused, setPaused] = useState(false);
  const [eventCount, setEventCount] = useState(0);
  const [filterType, setFilterType] = useState("all");

  useEffect(() => {
    // Generate initial events
    const initial = Array.from({ length: 15 }, (_, i) => generateEvent(i));
    setEvents(initial);
    setEventCount(15);
  }, []);

  useEffect(() => {
    if (paused) return;
    const interval = setInterval(() => {
      setEventCount((c) => c + 1);
      setEvents((prev) => [generateEvent(prev.length), ...prev].slice(0, 100));
    }, 2000 + Math.random() * 3000);
    return () => clearInterval(interval);
  }, [paused]);

  const filtered = filterType === "all" ? events : events.filter((e) => e.type === filterType);
  const typeIcon = { triage: Shield, analysis: Zap, action: CheckCircle, escalation: ArrowUpRight };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Live Activity</h1>
          <p className="text-sm text-slate-500 mt-1">Real-time agent actions across all workforces</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${paused ? "bg-yellow-400" : "bg-emerald-400 animate-pulse"}`} />
            <span className="text-xs text-slate-500">{paused ? "Paused" : "Live"}</span>
          </div>
          <button onClick={() => setPaused(!paused)} className="btn-secondary flex items-center gap-2 text-xs">
            {paused ? <Play size={14} /> : <Pause size={14} />}
            {paused ? "Resume" : "Pause"}
          </button>
        </div>
      </div>

      {/* Stats Bar */}
      <div className="grid grid-cols-4 gap-3">
        {[
          { label: "Events/min", value: paused ? "—" : "~15", color: "cyber" },
          { label: "Total Events", value: eventCount, color: "purple" },
          { label: "Escalations", value: events.filter((e) => e.type === "escalation").length, color: "amber" },
          { label: "Critical Actions", value: events.filter((e) => e.severity === "critical").length, color: "red" },
        ].map(({ label, value, color }) => (
          <div key={label} className="card text-center">
            <p className="text-xs text-slate-500">{label}</p>
            <p className={`text-xl font-bold text-${color}-400 mt-1`}>{value}</p>
          </div>
        ))}
      </div>

      {/* Filter */}
      <div className="flex items-center gap-2">
        {["all", "triage", "analysis", "action", "escalation"].map((t) => (
          <button
            key={t}
            onClick={() => setFilterType(t)}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
              filterType === t
                ? "bg-cyber-600/20 text-cyber-400 border border-cyber-500/30"
                : "bg-slate-800/60 text-slate-500 border border-slate-800 hover:text-slate-300"
            }`}
          >
            {t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>

      {/* Event Feed */}
      <div className="space-y-2 max-h-[550px] overflow-y-auto pr-1">
        {filtered.map((evt) => {
          const Icon = typeIcon[evt.type] || Zap;
          const wfColor = getWorkforceColor(evt.workforce);
          return (
            <div
              key={evt.id}
              className="flex items-start gap-3 p-4 rounded-xl bg-slate-900/60 border border-slate-800 hover:border-slate-700 transition-all"
            >
              <div className="mt-0.5">
                <Icon
                  size={16}
                  style={{ color: wfColor }}
                />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm text-slate-200">{evt.action}</p>
                <div className="flex items-center gap-3 mt-1.5">
                  <span
                    className="text-[10px] font-medium px-1.5 py-0.5 rounded"
                    style={{ backgroundColor: `${wfColor}20`, color: wfColor }}
                  >
                    {WORKFORCE_TYPES[evt.workforce]?.short}
                  </span>
                  <span className="text-[10px] text-slate-500">{evt.agent}</span>
                  <StatusBadge status={evt.severity} />
                  <span className="text-[10px] text-slate-600">
                    {(evt.confidence * 100).toFixed(0)}% conf · {evt.duration}s · {evt.tools} tools
                  </span>
                </div>
              </div>
              <div className="text-right flex-shrink-0">
                <p className="text-[10px] text-slate-600">
                  {new Date(evt.timestamp).toLocaleTimeString()}
                </p>
                {evt.type === "escalation" && (
                  <span className="text-[10px] text-amber-400 flex items-center gap-1 mt-1">
                    <ArrowUpRight size={10} /> Escalated
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
