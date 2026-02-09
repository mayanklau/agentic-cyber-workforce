import React, { useState } from "react";
import {
  Users,
  Search,
  Filter,
  ChevronDown,
  Play,
  Brain,
  Clock,
  CheckCircle,
  AlertTriangle,
  ArrowUpRight,
} from "lucide-react";
import { StatusBadge, LoadingSpinner } from "../components/MetricCard";
import { WORKFORCE_TYPES, formatPercent } from "../utils/constants";

const generateAgents = () => {
  const agents = [];
  Object.entries(WORKFORCE_TYPES).forEach(([key, wf]) => {
    wf.agents.forEach((name, i) => {
      agents.push({
        id: `${key}-${i}`,
        name,
        workforce: key,
        workforceLabel: wf.short,
        status: Math.random() > 0.15 ? "active" : "idle",
        totalActions: Math.floor(Math.random() * 2000) + 100,
        successRate: 0.82 + Math.random() * 0.16,
        avgConfidence: 0.75 + Math.random() * 0.2,
        escalationRate: Math.random() * 0.12,
        avgResponseTime: (Math.random() * 4 + 0.3).toFixed(1),
        lastAction: `${Math.floor(Math.random() * 55) + 1}m ago`,
        memorySize: Math.floor(Math.random() * 500) + 50,
      });
    });
  });
  return agents;
};

export default function Agents() {
  const [agents] = useState(generateAgents);
  const [search, setSearch] = useState("");
  const [filterWorkforce, setFilterWorkforce] = useState("all");
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [taskInput, setTaskInput] = useState("");
  const [taskResult, setTaskResult] = useState(null);
  const [executing, setExecuting] = useState(false);

  const filtered = agents.filter((a) => {
    if (filterWorkforce !== "all" && a.workforce !== filterWorkforce) return false;
    if (search && !a.name.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  const handleExecute = async () => {
    if (!taskInput.trim() || !selectedAgent) return;
    setExecuting(true);
    setTaskResult(null);
    // Simulate execution
    await new Promise((r) => setTimeout(r, 1500));
    setTaskResult({
      action: taskInput,
      confidence: 0.85 + Math.random() * 0.12,
      reasoning: `Analyzed the request and determined the optimal response. Applied ${selectedAgent.name} expertise to process the input and generate actionable results.`,
      tools_used: ["knowledge_graph_query", "policy_engine", "threat_intel_lookup"],
      escalated: Math.random() > 0.85,
      duration: (Math.random() * 3 + 0.5).toFixed(2),
    });
    setExecuting(false);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Agent Fleet</h1>
          <p className="text-sm text-slate-500 mt-1">
            {agents.length} agents across {Object.keys(WORKFORCE_TYPES).length} workforces
          </p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3">
        <div className="relative flex-1 max-w-xs">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            placeholder="Search agents..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2 bg-slate-900 border border-slate-800 rounded-lg text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-cyber-500/50"
          />
        </div>
        <select
          value={filterWorkforce}
          onChange={(e) => setFilterWorkforce(e.target.value)}
          className="bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-cyber-500/50"
        >
          <option value="all">All Workforces</option>
          {Object.entries(WORKFORCE_TYPES).map(([key, wf]) => (
            <option key={key} value={key}>{wf.short} — {wf.label}</option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Agent List */}
        <div className="lg:col-span-2 space-y-2">
          {filtered.map((agent) => (
            <div
              key={agent.id}
              onClick={() => { setSelectedAgent(agent); setTaskResult(null); }}
              className={`flex items-center justify-between p-4 rounded-xl border transition-all cursor-pointer ${
                selectedAgent?.id === agent.id
                  ? "bg-slate-800/60 border-cyber-500/40"
                  : "bg-slate-900/60 border-slate-800 hover:border-slate-700"
              }`}
            >
              <div className="flex items-center gap-3">
                <div className={`status-dot ${agent.status === "active" ? "status-dot-active" : "status-dot-idle"}`} />
                <div>
                  <p className="text-sm font-medium text-slate-200">{agent.name}</p>
                  <p className="text-xs text-slate-500">{agent.workforceLabel} Workforce</p>
                </div>
              </div>
              <div className="flex items-center gap-6 text-xs">
                <div className="text-center hidden md:block">
                  <p className="text-slate-200 font-medium">{agent.totalActions}</p>
                  <p className="text-slate-600">actions</p>
                </div>
                <div className="text-center hidden md:block">
                  <p className="text-emerald-400 font-medium">{formatPercent(agent.successRate)}</p>
                  <p className="text-slate-600">success</p>
                </div>
                <div className="text-center hidden md:block">
                  <p className="text-cyber-400 font-medium">{formatPercent(agent.avgConfidence)}</p>
                  <p className="text-slate-600">confidence</p>
                </div>
                <div className="text-center">
                  <p className="text-slate-400">{agent.lastAction}</p>
                  <p className="text-slate-600">last active</p>
                </div>
                <StatusBadge status={agent.status} />
              </div>
            </div>
          ))}
        </div>

        {/* Agent Detail + Execution Panel */}
        <div className="space-y-4">
          {selectedAgent ? (
            <>
              <div className="card">
                <div className="flex items-center gap-3 mb-4">
                  <div className="w-10 h-10 rounded-lg bg-cyber-500/10 border border-cyber-500/20 flex items-center justify-center">
                    <Brain size={20} className="text-cyber-400" />
                  </div>
                  <div>
                    <h3 className="text-sm font-semibold text-white">{selectedAgent.name}</h3>
                    <p className="text-xs text-slate-500">{selectedAgent.workforceLabel} Workforce</p>
                  </div>
                </div>

                <div className="space-y-3">
                  {[
                    { label: "Total Actions", value: selectedAgent.totalActions, icon: Play },
                    { label: "Success Rate", value: formatPercent(selectedAgent.successRate), icon: CheckCircle },
                    { label: "Avg Confidence", value: formatPercent(selectedAgent.avgConfidence), icon: Brain },
                    { label: "Escalation Rate", value: formatPercent(selectedAgent.escalationRate), icon: ArrowUpRight },
                    { label: "Avg Response", value: `${selectedAgent.avgResponseTime}s`, icon: Clock },
                    { label: "Memory Items", value: selectedAgent.memorySize, icon: Brain },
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

              {/* Task Execution */}
              <div className="card">
                <h4 className="text-sm font-semibold text-slate-300 mb-3">Execute Task</h4>
                <textarea
                  value={taskInput}
                  onChange={(e) => setTaskInput(e.target.value)}
                  placeholder={`Describe a task for ${selectedAgent.name}...`}
                  rows={3}
                  className="w-full bg-slate-800/60 border border-slate-700 rounded-lg p-3 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-cyber-500/50 resize-none"
                />
                <button
                  onClick={handleExecute}
                  disabled={executing || !taskInput.trim()}
                  className="btn-primary w-full mt-3 flex items-center justify-center gap-2 disabled:opacity-50"
                >
                  {executing ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                      Executing...
                    </>
                  ) : (
                    <>
                      <Play size={14} /> Execute
                    </>
                  )}
                </button>

                {taskResult && (
                  <div className="mt-4 p-3 rounded-lg bg-slate-800/40 border border-slate-700 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs text-slate-500">Result</span>
                      <span className="text-xs text-emerald-400">
                        {taskResult.duration}s · {formatPercent(taskResult.confidence)} confidence
                      </span>
                    </div>
                    <p className="text-xs text-slate-300">{taskResult.reasoning}</p>
                    <div className="flex flex-wrap gap-1.5 mt-2">
                      {taskResult.tools_used.map((t) => (
                        <span key={t} className="badge bg-slate-700/50 text-slate-400 border-slate-600 text-[10px]">
                          {t}
                        </span>
                      ))}
                    </div>
                    {taskResult.escalated && (
                      <div className="flex items-center gap-2 mt-2 p-2 rounded bg-yellow-500/10 border border-yellow-500/20">
                        <AlertTriangle size={12} className="text-yellow-400" />
                        <span className="text-[10px] text-yellow-400">Escalated for human review</span>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </>
          ) : (
            <div className="card flex flex-col items-center justify-center py-12">
              <Users size={40} className="text-slate-700 mb-3" />
              <p className="text-sm text-slate-500">Select an agent to view details</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
