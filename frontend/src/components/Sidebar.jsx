import React from "react";
import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Shield,
  Users,
  AlertTriangle,
  DollarSign,
  GitBranch,
  Activity,
  Settings,
} from "lucide-react";

const NAV_ITEMS = [
  { to: "/", icon: LayoutDashboard, label: "Dashboard" },
  { to: "/workforces", icon: Shield, label: "Workforces" },
  { to: "/agents", icon: Users, label: "Agents" },
  { to: "/incidents", icon: AlertTriangle, label: "Incidents" },
  { to: "/billing", icon: DollarSign, label: "Billing & ROI" },
  { to: "/knowledge-graph", icon: GitBranch, label: "Knowledge Graph" },
  { to: "/activity", icon: Activity, label: "Live Activity" },
];

export default function Sidebar() {
  return (
    <aside className="fixed left-0 top-0 h-screen w-64 bg-slate-950 border-r border-slate-800 flex flex-col z-50">
      {/* Logo */}
      <div className="p-5 border-b border-slate-800">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-cyber-500 to-blue-600 flex items-center justify-center">
            <Shield size={20} className="text-white" />
          </div>
          <div>
            <h1 className="text-sm font-bold text-white leading-tight">
              Agentic Cyber
            </h1>
            <p className="text-[10px] text-cyber-400 font-medium tracking-wider uppercase">
              Defense Workforce
            </p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-4 px-3 space-y-1 overflow-y-auto">
        {NAV_ITEMS.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? "bg-cyber-600/20 text-cyber-400 border border-cyber-500/30"
                  : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
              }`
            }
          >
            <Icon size={18} />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-slate-800">
        <NavLink
          to="/settings"
          className="flex items-center gap-3 px-3 py-2 rounded-lg text-sm text-slate-500 hover:text-slate-300 transition-colors"
        >
          <Settings size={18} />
          Settings
        </NavLink>
        <p className="text-[10px] text-slate-600 mt-3 px-3">
          v1.0.0 · Workforce Investment Pattern
        </p>
      </div>
    </aside>
  );
}
