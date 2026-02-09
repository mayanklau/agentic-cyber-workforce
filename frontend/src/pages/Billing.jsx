import React, { useState } from "react";
import {
  DollarSign,
  TrendingUp,
  Users,
  Zap,
  ArrowDown,
  Calculator,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  LineChart,
  Line,
} from "recharts";
import { WORKFORCE_TYPES, formatCurrency, getWorkforceColor } from "../utils/constants";

const generateBillingData = () =>
  Object.entries(WORKFORCE_TYPES).map(([key, wf]) => {
    const agentCount = wf.agents.length;
    const actionsMonth = Math.floor(Math.random() * 8000) + 2000;
    const agentCost = wf.basePrice * agentCount;
    const actionCost = actionsMonth * 0.05;
    const totalCost = agentCost + actionCost;
    const humanEquiv = agentCount * 2;
    const humanCost = humanEquiv * 8500; // avg monthly loaded cost per analyst
    const savings = humanCost - totalCost;
    return {
      workforce: wf.short,
      key,
      agentCount,
      actionsMonth,
      agentCost,
      actionCost,
      totalCost,
      humanEquiv,
      humanCost,
      savings,
      roi: ((savings / totalCost) * 100).toFixed(0),
      color: getWorkforceColor(key),
    };
  });

const generateMonthlyTrend = () => {
  const months = ["Aug", "Sep", "Oct", "Nov", "Dec", "Jan"];
  return months.map((m, i) => ({
    month: m,
    agentCost: 4000 + i * 800 + Math.random() * 500,
    humanEquivCost: 35000 + i * 2000,
    savings: 30000 + i * 1200 + Math.random() * 800,
  }));
};

export default function Billing() {
  const [billingData] = useState(generateBillingData);
  const [trendData] = useState(generateMonthlyTrend);

  const totals = billingData.reduce(
    (acc, b) => ({
      agentCost: acc.agentCost + b.totalCost,
      humanCost: acc.humanCost + b.humanCost,
      savings: acc.savings + b.savings,
      agents: acc.agents + b.agentCount,
      humans: acc.humans + b.humanEquiv,
    }),
    { agentCost: 0, humanCost: 0, savings: 0, agents: 0, humans: 0 }
  );

  const comparisonData = billingData.map((b) => ({
    name: b.workforce,
    "Agent Cost": b.totalCost,
    "Human Equivalent": b.humanCost,
    fill: b.color,
  }));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Billing & ROI</h1>
        <p className="text-sm text-slate-500 mt-1">Per-agent pricing model — the workforce investment pattern</p>
      </div>

      {/* Top Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="card text-center">
          <DollarSign size={20} className="text-cyber-400 mx-auto" />
          <p className="text-2xl font-bold text-white mt-2">{formatCurrency(totals.agentCost)}</p>
          <p className="text-xs text-slate-500">Monthly Agent Cost</p>
        </div>
        <div className="card text-center">
          <Users size={20} className="text-red-400 mx-auto" />
          <p className="text-2xl font-bold text-white mt-2">{formatCurrency(totals.humanCost)}</p>
          <p className="text-xs text-slate-500">Human Equivalent Cost</p>
        </div>
        <div className="card text-center border-emerald-500/20 bg-emerald-500/5">
          <ArrowDown size={20} className="text-emerald-400 mx-auto" />
          <p className="text-2xl font-bold text-emerald-400 mt-2">{formatCurrency(totals.savings)}</p>
          <p className="text-xs text-slate-500">Monthly Savings</p>
        </div>
        <div className="card text-center border-amber-500/20 bg-amber-500/5">
          <TrendingUp size={20} className="text-amber-400 mx-auto" />
          <p className="text-2xl font-bold text-amber-400 mt-2">
            {((totals.savings / totals.agentCost) * 100).toFixed(0)}%
          </p>
          <p className="text-xs text-slate-500">ROI</p>
        </div>
      </div>

      {/* Cost Comparison Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="card">
          <h3 className="text-sm font-semibold text-slate-300 mb-4">Agent vs Human Cost by Workforce</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={comparisonData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="name" tick={{ fill: "#64748b", fontSize: 11 }} />
              <YAxis tick={{ fill: "#64748b", fontSize: 10 }} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
              <Tooltip
                contentStyle={{ background: "#0f172a", border: "1px solid #334155", borderRadius: 8 }}
                formatter={(v) => formatCurrency(v)}
              />
              <Legend />
              <Bar dataKey="Agent Cost" fill="#2ba3ff" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Human Equivalent" fill="#ef4444" radius={[4, 4, 0, 0]} opacity={0.6} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h3 className="text-sm font-semibold text-slate-300 mb-4">Savings Trend (6 Months)</h3>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={trendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="month" tick={{ fill: "#64748b", fontSize: 11 }} />
              <YAxis tick={{ fill: "#64748b", fontSize: 10 }} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
              <Tooltip
                contentStyle={{ background: "#0f172a", border: "1px solid #334155", borderRadius: 8 }}
                formatter={(v) => formatCurrency(v)}
              />
              <Legend />
              <Line type="monotone" dataKey="agentCost" name="Agent Cost" stroke="#2ba3ff" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="humanEquivCost" name="Human Cost" stroke="#ef4444" strokeWidth={2} dot={false} strokeDasharray="5 5" />
              <Line type="monotone" dataKey="savings" name="Savings" stroke="#10b981" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Detailed Breakdown Table */}
      <div className="card overflow-x-auto">
        <h3 className="text-sm font-semibold text-slate-300 mb-4">Workforce Billing Breakdown</h3>
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-slate-800">
              {["Workforce", "Agents", "Actions/mo", "Agent Cost", "Action Cost", "Total", "Human Equiv", "Savings", "ROI"].map((h) => (
                <th key={h} className="text-left text-xs text-slate-500 font-medium pb-3 px-2">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {billingData.map((b) => (
              <tr key={b.key} className="border-b border-slate-800/50 hover:bg-slate-800/30">
                <td className="py-3 px-2">
                  <span className="flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full" style={{ backgroundColor: b.color }} />
                    <span className="text-slate-200 font-medium">{b.workforce}</span>
                  </span>
                </td>
                <td className="py-3 px-2 text-slate-300">{b.agentCount}</td>
                <td className="py-3 px-2 text-slate-300">{b.actionsMonth.toLocaleString()}</td>
                <td className="py-3 px-2 text-slate-300">{formatCurrency(b.agentCost)}</td>
                <td className="py-3 px-2 text-slate-300">{formatCurrency(b.actionCost)}</td>
                <td className="py-3 px-2 text-white font-medium">{formatCurrency(b.totalCost)}</td>
                <td className="py-3 px-2 text-red-400">{formatCurrency(b.humanCost)}</td>
                <td className="py-3 px-2 text-emerald-400 font-medium">{formatCurrency(b.savings)}</td>
                <td className="py-3 px-2 text-amber-400 font-bold">{b.roi}%</td>
              </tr>
            ))}
            <tr className="bg-slate-800/30">
              <td className="py-3 px-2 text-white font-bold">Total</td>
              <td className="py-3 px-2 text-white font-bold">{totals.agents}</td>
              <td className="py-3 px-2" />
              <td className="py-3 px-2" />
              <td className="py-3 px-2" />
              <td className="py-3 px-2 text-white font-bold">{formatCurrency(totals.agentCost)}</td>
              <td className="py-3 px-2 text-red-400 font-bold">{formatCurrency(totals.humanCost)}</td>
              <td className="py-3 px-2 text-emerald-400 font-bold">{formatCurrency(totals.savings)}</td>
              <td className="py-3 px-2 text-amber-400 font-bold">{((totals.savings / totals.agentCost) * 100).toFixed(0)}%</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}
