// Workforce type definitions mirroring backend config
export const WORKFORCE_TYPES = {
  dlp: {
    label: "Data Loss Prevention",
    short: "DLP",
    icon: "Shield",
    color: "blue",
    description: "Intelligent data protection across endpoints, cloud, and network",
    basePrice: 299,
    agents: ["PolicyCreator", "IncidentTriager", "LeakInvestigator", "ResponseExecutor"],
  },
  appsec: {
    label: "Application Security",
    short: "AppSec",
    icon: "Code",
    color: "purple",
    description: "Automated vulnerability finding, triage, and developer remediation",
    basePrice: 349,
    agents: ["FindingTriager", "ExploitabilityAssessor", "DeveloperGuide", "RemediationDriver"],
  },
  vm: {
    label: "Vulnerability Management",
    short: "VM",
    icon: "Bug",
    color: "orange",
    description: "Risk-based prioritization, patching, and lifecycle management",
    basePrice: 399,
    agents: ["VulnTriager", "RiskPrioritizer", "TicketManager", "PatchValidator", "LoopCloser"],
  },
  cspm: {
    label: "Cloud Security Posture",
    short: "CSPM",
    icon: "Cloud",
    color: "cyan",
    description: "Multi-cloud misconfiguration detection, IaC remediation, compliance",
    basePrice: 449,
    agents: ["MisconfigTriager", "RiskInvestigator", "RemediationGenerator", "ComplianceVerifier"],
  },
  edr: {
    label: "Endpoint Detection & Response",
    short: "EDR",
    icon: "Monitor",
    color: "red",
    description: "Alert analysis, threat hunting, incident response, forensics",
    basePrice: 499,
    agents: ["AlertAnalyzer", "ThreatHunter", "IncidentResponder", "ForensicAnalyst"],
  },
  xdr: {
    label: "Extended Detection & Response",
    short: "XDR",
    icon: "Network",
    color: "emerald",
    description: "Cross-domain correlation, unified investigation, automated response",
    basePrice: 599,
    agents: ["SignalCorrelator", "UnifiedInvestigator", "ResponseOrchestrator"],
  },
};

export const SEVERITY_CONFIG = {
  critical: { class: "badge-critical", label: "Critical" },
  high: { class: "badge-high", label: "High" },
  medium: { class: "badge-medium", label: "Medium" },
  low: { class: "badge-low", label: "Low" },
};

export const formatNumber = (n) => {
  if (n >= 1000000) return `${(n / 1000000).toFixed(1)}M`;
  if (n >= 1000) return `${(n / 1000).toFixed(1)}K`;
  return n.toString();
};

export const formatCurrency = (n) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(n);

export const formatPercent = (n) => `${(n * 100).toFixed(1)}%`;

export const getWorkforceColor = (type) => {
  const colors = {
    dlp: "#3b82f6",
    appsec: "#a855f7",
    vm: "#f97316",
    cspm: "#06b6d4",
    edr: "#ef4444",
    xdr: "#10b981",
  };
  return colors[type] || "#64748b";
};
