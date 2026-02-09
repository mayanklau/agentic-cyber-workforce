import React from "react";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";

export function MetricCard({ label, value, subtitle, trend, icon: Icon, color = "cyber" }) {
  const trendIcon =
    trend > 0 ? <TrendingUp size={14} /> : trend < 0 ? <TrendingDown size={14} /> : <Minus size={14} />;
  const trendColor =
    trend > 0 ? "text-emerald-400" : trend < 0 ? "text-red-400" : "text-slate-500";

  return (
    <div className="card-hover">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs text-slate-500 uppercase tracking-wider font-medium">{label}</p>
          <p className="text-2xl font-bold mt-1 text-white">{value}</p>
          {subtitle && <p className="text-xs text-slate-400 mt-1">{subtitle}</p>}
        </div>
        <div className="flex flex-col items-end gap-2">
          {Icon && (
            <div className={`w-10 h-10 rounded-lg bg-${color}-500/10 border border-${color}-500/20 flex items-center justify-center`}>
              <Icon size={20} className={`text-${color}-400`} />
            </div>
          )}
          {trend !== undefined && (
            <span className={`flex items-center gap-1 text-xs font-medium ${trendColor}`}>
              {trendIcon}
              {Math.abs(trend)}%
            </span>
          )}
        </div>
      </div>
    </div>
  );
}

export function StatusBadge({ status }) {
  const map = {
    active: "badge-active",
    idle: "badge-idle",
    deployed: "badge-active",
    undeployed: "badge-idle",
    critical: "badge-critical",
    high: "badge-high",
    medium: "badge-medium",
    low: "badge-low",
    resolved: "bg-emerald-500/20 text-emerald-400 border border-emerald-500/30",
    investigating: "bg-yellow-500/20 text-yellow-400 border border-yellow-500/30",
    open: "bg-red-500/20 text-red-400 border border-red-500/30",
  };
  return (
    <span className={`badge ${map[status] || "badge-idle"}`}>
      {status}
    </span>
  );
}

export function LoadingSpinner({ text = "Loading..." }) {
  return (
    <div className="flex items-center justify-center p-12">
      <div className="flex flex-col items-center gap-3">
        <div className="w-8 h-8 border-2 border-cyber-500/30 border-t-cyber-400 rounded-full animate-spin" />
        <p className="text-sm text-slate-500">{text}</p>
      </div>
    </div>
  );
}

export function ErrorBanner({ message, onRetry }) {
  return (
    <div className="card border-red-500/30 bg-red-500/5">
      <div className="flex items-center justify-between">
        <p className="text-sm text-red-400">{message}</p>
        {onRetry && (
          <button onClick={onRetry} className="btn-secondary text-xs">
            Retry
          </button>
        )}
      </div>
    </div>
  );
}

export function EmptyState({ icon: Icon, title, description }) {
  return (
    <div className="flex flex-col items-center justify-center p-12 text-center">
      {Icon && <Icon size={48} className="text-slate-700 mb-4" />}
      <h3 className="text-lg font-semibold text-slate-400">{title}</h3>
      {description && <p className="text-sm text-slate-600 mt-1 max-w-md">{description}</p>}
    </div>
  );
}
