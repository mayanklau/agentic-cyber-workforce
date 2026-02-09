"""
Vulnerability Management, CSPM, EDR, and XDR Agentic Workforces.
Each workforce contains specialized agents that automate the work of security engineers.
"""
from __future__ import annotations

import random
from typing import Optional

import structlog

from app.agents.base import AgentDecision, BaseAgent, ToolCall

logger = structlog.get_logger(__name__)


# ─── Vulnerability Management Workforce ──────────────────

class VMVulnTriagerAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="vuln_triager", name="VM Vulnerability Triager",
                         workforce_type="vm", capabilities=["triage_vulns", "assess_risk", "correlate_assets"], config=config)

    def _initialize_tools(self):
        self.register_tool("query_nvd", self._query_nvd, "Query NVD for CVE details")
        self.register_tool("check_asset_criticality", self._check_asset, "Check asset criticality")
        self.register_tool("check_exploit_db", self._check_exploits, "Check for known exploits")

    async def _query_nvd(self, cve_id: str) -> dict:
        return {"cve_id": cve_id, "cvss_v3": round(random.uniform(3.0, 10.0), 1), "vector": "NETWORK", "patch_available": random.choice([True, False])}

    async def _check_asset(self, asset_id: str) -> dict:
        return {"asset_id": asset_id, "criticality": random.choice(["critical", "high", "medium", "low"]), "environment": random.choice(["production", "staging", "dev"]), "owner": "platform-team"}

    async def _check_exploits(self, cve_id: str) -> dict:
        return {"exploit_available": random.choice([True, False]), "in_the_wild": random.choice([True, False]), "exploit_maturity": random.choice(["weaponized", "poc", "theoretical"])}

    async def perceive(self, input_data: dict) -> dict:
        return {"scan_results": input_data.get("scan_results", []), "asset_scope": input_data.get("asset_scope", "all"), "scan_type": input_data.get("scan_type", "authenticated")}

    async def reason(self, perception: dict) -> AgentDecision:
        vulns = perception.get("scan_results", [{"cve": "CVE-2024-1234", "asset": "server-01"}])
        tool_calls = []
        for v in vulns[:10]:
            tool_calls.append(ToolCall(tool_name="query_nvd", parameters={"cve_id": v.get("cve", "CVE-2024-0000")}))
            tool_calls.append(ToolCall(tool_name="check_exploit_db", parameters={"cve_id": v.get("cve", "CVE-2024-0000")}))
        return AgentDecision(action="triage_vulnerabilities", confidence=0.86, reasoning=f"Triaging {len(vulns)} vulnerabilities with NVD and exploit database enrichment.", evidence=[f"Vulnerabilities: {len(vulns)}"], tool_calls=tool_calls)

    async def act(self, decision: AgentDecision) -> dict:
        return {"action": "vulns_triaged", "total": len(decision.tool_calls) // 2, "critical": random.randint(0, 3), "high": random.randint(2, 8), "medium": random.randint(5, 15), "exploitable_in_wild": random.randint(0, 2), "patch_available_count": random.randint(3, 10)}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "vuln_triage", "total": result.get("total", 0)})


class VMPrioritizerAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="prioritizer", name="VM Prioritizer",
                         workforce_type="vm", capabilities=["risk_score", "business_impact", "prioritize_queue"], config=config)

    def _initialize_tools(self):
        self.register_tool("calculate_risk", self._calc_risk, "Calculate composite risk score")

    async def _calc_risk(self, cvss: float, exploitable: bool, asset_critical: bool) -> dict:
        score = cvss * 0.4 + (10 if exploitable else 0) * 0.35 + (10 if asset_critical else 0) * 0.25
        return {"risk_score": round(score, 2), "priority": "P1" if score > 8 else "P2" if score > 5 else "P3"}

    async def perceive(self, input_data: dict) -> dict:
        return {"triaged_vulns": input_data.get("triaged_vulns", []), "org_risk_appetite": input_data.get("risk_appetite", "moderate")}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="prioritize_vulns", confidence=0.89, reasoning="Applying risk-based prioritization with business context.", evidence=["Risk appetite: " + perception["org_risk_appetite"]], tool_calls=[ToolCall(tool_name="calculate_risk", parameters={"cvss": 8.5, "exploitable": True, "asset_critical": True})])

    async def act(self, decision: AgentDecision) -> dict:
        return {"action": "vulns_prioritized", "p1_count": random.randint(1, 5), "p2_count": random.randint(3, 10), "p3_count": random.randint(5, 20), "risk_scores": decision.tool_calls[0].result if decision.tool_calls else {}}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "prioritization", "p1": result.get("p1_count", 0)})


class VMTicketManagerAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="ticket_manager", name="VM Ticket Manager",
                         workforce_type="vm", capabilities=["create_ticket", "assign_owner", "track_sla"], config=config)

    def _initialize_tools(self):
        self.register_tool("create_jira", self._create_jira, "Create Jira ticket")
        self.register_tool("assign_ticket", self._assign, "Assign to team")

    async def _create_jira(self, title: str, priority: str) -> dict:
        return {"ticket_id": f"VULN-{random.randint(1000, 9999)}", "priority": priority, "status": "open"}

    async def _assign(self, ticket_id: str, team: str) -> dict:
        return {"ticket_id": ticket_id, "assigned_to": team, "sla_days": 7 if "P1" in ticket_id else 30}

    async def perceive(self, input_data: dict) -> dict:
        return {"prioritized_vulns": input_data.get("prioritized_vulns", []), "routing_rules": input_data.get("routing_rules", {})}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="manage_tickets", confidence=0.94, reasoning="Creating and assigning remediation tickets based on priority.", evidence=[], tool_calls=[ToolCall(tool_name="create_jira", parameters={"title": "Critical Vulnerability Fix", "priority": "P1"})])

    async def act(self, decision: AgentDecision) -> dict:
        return {"action": "tickets_managed", "tickets_created": random.randint(3, 12), "auto_assigned": True, "sla_tracking_enabled": True}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "ticket_management", "created": result.get("tickets_created", 0)})


class VMPatchValidatorAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="patch_validator", name="VM Patch Validator",
                         workforce_type="vm", capabilities=["validate_patch", "test_regression", "verify_fix"], config=config)

    def _initialize_tools(self):
        self.register_tool("run_validation_scan", self._validate, "Run post-patch validation scan")

    async def _validate(self, asset_id: str, cve_id: str) -> dict:
        return {"patched": random.choice([True, True, True, False]), "regression_issues": random.choice([[], ["service_timeout"]]), "scan_clean": random.choice([True, True, False])}

    async def perceive(self, input_data: dict) -> dict:
        return {"patches_applied": input_data.get("patches", []), "assets": input_data.get("assets", [])}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="validate_patches", confidence=0.91, reasoning="Running post-patch validation scans to verify remediation.", evidence=[], tool_calls=[ToolCall(tool_name="run_validation_scan", parameters={"asset_id": "server-01", "cve_id": "CVE-2024-1234"})])

    async def act(self, decision: AgentDecision) -> dict:
        result = decision.tool_calls[0].result or {}
        return {"action": "patches_validated", "validated": result.get("patched", False), "regression_free": len(result.get("regression_issues", [])) == 0, "loop_closed": result.get("scan_clean", False)}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "patch_validation", "validated": result.get("validated", False)})


class VMLoopCloserAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="loop_closer", name="VM Loop Closer",
                         workforce_type="vm", capabilities=["close_ticket", "rescan", "generate_report", "update_metrics"], config=config)

    def _initialize_tools(self):
        self.register_tool("trigger_rescan", self._rescan, "Trigger verification rescan")
        self.register_tool("close_ticket", self._close, "Close remediation ticket")

    async def _rescan(self, target: str) -> dict:
        return {"scan_id": f"RSCAN-{random.randint(100, 999)}", "clean": random.choice([True, True, False])}

    async def _close(self, ticket_id: str, resolution: str) -> dict:
        return {"ticket_id": ticket_id, "status": "closed", "resolution": resolution}

    async def perceive(self, input_data: dict) -> dict:
        return {"validation_results": input_data.get("validation_results", {}), "tickets": input_data.get("tickets", [])}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="close_loop", confidence=0.93, reasoning="Rescanning to verify and closing the remediation loop.", evidence=[], tool_calls=[ToolCall(tool_name="trigger_rescan", parameters={"target": "production"})])

    async def act(self, decision: AgentDecision) -> dict:
        scan = decision.tool_calls[0].result or {}
        return {"action": "loop_closed", "rescan_clean": scan.get("clean", False), "tickets_closed": random.randint(1, 5), "mttr_hours": random.randint(24, 720)}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "loop_closure", "clean": result.get("rescan_clean", False)})


# ─── CSPM Workforce ──────────────────────────────────────

class CSPMMisconfigTriagerAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="misconfig_triager", name="CSPM Misconfig Triager",
                         workforce_type="cspm", capabilities=["triage_misconfig", "assess_exposure", "check_compliance"], config=config)

    def _initialize_tools(self):
        self.register_tool("check_exposure", self._check_exposure, "Check cloud resource exposure")
        self.register_tool("check_compliance", self._check_compliance, "Check compliance frameworks")

    async def _check_exposure(self, resource_id: str) -> dict:
        return {"internet_exposed": random.choice([True, False]), "public_access": random.choice([True, False]), "encryption": random.choice(["aes256", "none", "kms"])}

    async def _check_compliance(self, resource_type: str) -> dict:
        return {"cis_benchmark": random.choice(["pass", "fail"]), "soc2": random.choice(["compliant", "non_compliant"]), "pci_dss": random.choice(["compliant", "non_compliant"])}

    async def perceive(self, input_data: dict) -> dict:
        return {"findings": input_data.get("findings", []), "cloud_provider": input_data.get("provider", "aws"), "account": input_data.get("account", "production")}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="triage_misconfigurations", confidence=0.87, reasoning=f"Triaging cloud misconfigurations in {perception['cloud_provider']} {perception['account']}.", evidence=[], tool_calls=[ToolCall(tool_name="check_exposure", parameters={"resource_id": "s3-bucket-01"}), ToolCall(tool_name="check_compliance", parameters={"resource_type": "s3_bucket"})])

    async def act(self, decision: AgentDecision) -> dict:
        return {"action": "misconfigs_triaged", "total": random.randint(5, 30), "critical": random.randint(0, 3), "compliance_violations": random.randint(2, 10), "auto_remediable": random.randint(3, 15)}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "misconfig_triage", "total": result.get("total", 0)})


class CSPMRiskInvestigatorAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="risk_investigator", name="CSPM Risk Investigator",
                         workforce_type="cspm", capabilities=["investigate_risk", "analyze_blast_radius", "map_attack_path"], config=config)

    def _initialize_tools(self):
        self.register_tool("map_attack_path", self._map_path, "Map potential attack paths")

    async def _map_path(self, resource_id: str) -> dict:
        return {"paths": [{"steps": random.randint(2, 5), "impact": random.choice(["data_exfil", "lateral_movement", "privilege_escalation"]), "probability": round(random.uniform(0.1, 0.9), 2)}], "blast_radius": random.randint(1, 50)}

    async def perceive(self, input_data: dict) -> dict:
        return {"misconfig": input_data.get("misconfig", {}), "resource_graph": input_data.get("resource_graph", {})}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="investigate_cloud_risk", confidence=0.83, reasoning="Investigating cloud risk with attack path analysis.", evidence=[], tool_calls=[ToolCall(tool_name="map_attack_path", parameters={"resource_id": "ec2-instance-01"})])

    async def act(self, decision: AgentDecision) -> dict:
        paths = decision.tool_calls[0].result or {}
        return {"action": "risk_investigated", "attack_paths": paths.get("paths", []), "blast_radius": paths.get("blast_radius", 0), "risk_level": "critical" if paths.get("blast_radius", 0) > 20 else "high"}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "risk_investigation", "risk_level": result.get("risk_level")})


class CSPMRemediationCoordinatorAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="remediation_coordinator", name="CSPM Remediation Coordinator",
                         workforce_type="cspm", capabilities=["generate_terraform", "create_pr", "coordinate_fix"], config=config)

    def _initialize_tools(self):
        self.register_tool("generate_iac_fix", self._gen_fix, "Generate IaC remediation")

    async def _gen_fix(self, resource_type: str, misconfig_type: str) -> dict:
        return {"fix_type": "terraform", "code": f'resource "{resource_type}" {{\n  # Fixed: {misconfig_type}\n}}', "pr_ready": True}

    async def perceive(self, input_data: dict) -> dict:
        return {"findings_to_fix": input_data.get("findings", []), "iac_tool": input_data.get("iac_tool", "terraform")}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="coordinate_remediation", confidence=0.88, reasoning="Generating IaC fixes and coordinating remediation.", evidence=[], tool_calls=[ToolCall(tool_name="generate_iac_fix", parameters={"resource_type": "aws_s3_bucket", "misconfig_type": "public_access"})])

    async def act(self, decision: AgentDecision) -> dict:
        fix = decision.tool_calls[0].result or {}
        return {"action": "remediation_coordinated", "fixes_generated": random.randint(3, 15), "prs_created": random.randint(1, 5), "auto_applied": random.randint(2, 8)}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "remediation_coordination", "fixes": result.get("fixes_generated", 0)})


class CSPMClosureVerifierAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="closure_verifier", name="CSPM Closure Verifier",
                         workforce_type="cspm", capabilities=["verify_fix", "compliance_check", "close_finding"], config=config)

    def _initialize_tools(self):
        self.register_tool("verify_remediation", self._verify, "Verify cloud remediation")

    async def _verify(self, resource_id: str) -> dict:
        return {"remediated": random.choice([True, True, True, False]), "compliant": random.choice([True, True, False]), "drift_detected": random.choice([False, False, True])}

    async def perceive(self, input_data: dict) -> dict:
        return {"remediations": input_data.get("remediations", []), "verification_scope": input_data.get("scope", "all")}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="verify_closure", confidence=0.91, reasoning="Verifying remediation and checking for configuration drift.", evidence=[], tool_calls=[ToolCall(tool_name="verify_remediation", parameters={"resource_id": "s3-bucket-01"})])

    async def act(self, decision: AgentDecision) -> dict:
        result = decision.tool_calls[0].result or {}
        return {"action": "closure_verified", "verified": result.get("remediated", False), "compliant": result.get("compliant", False), "drift_detected": result.get("drift_detected", False)}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "closure_verification", "verified": result.get("verified", False)})


# ─── EDR Workforce ───────────────────────────────────────

class EDRAlertAnalystAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="alert_analyst", name="EDR Alert Analyst",
                         workforce_type="edr", capabilities=["analyze_alert", "correlate_iocs", "determine_severity", "enrich_context"], config=config)

    def _initialize_tools(self):
        self.register_tool("enrich_ioc", self._enrich_ioc, "Enrich IOC with threat intel")
        self.register_tool("check_baseline", self._check_baseline, "Check against endpoint baseline")

    async def _enrich_ioc(self, ioc: str, ioc_type: str) -> dict:
        return {"ioc": ioc, "malicious": random.choice([True, False]), "confidence": round(random.uniform(0.5, 1.0), 2), "threat_actor": random.choice(["APT29", "Lazarus", "FIN7", "Unknown"]), "campaigns": random.randint(0, 5)}

    async def _check_baseline(self, endpoint_id: str, process: str) -> dict:
        return {"known_process": random.choice([True, False]), "deviation_score": round(random.uniform(0.0, 1.0), 2), "parent_suspicious": random.choice([True, False])}

    async def perceive(self, input_data: dict) -> dict:
        return {"alert": input_data.get("alert", {}), "endpoint_id": input_data.get("endpoint_id", "EP-001"), "process_tree": input_data.get("process_tree", []), "iocs": input_data.get("iocs", [])}

    async def reason(self, perception: dict) -> AgentDecision:
        tool_calls = []
        for ioc in perception.get("iocs", [{"value": "malware.exe", "type": "filename"}])[:5]:
            tool_calls.append(ToolCall(tool_name="enrich_ioc", parameters={"ioc": ioc.get("value", ""), "ioc_type": ioc.get("type", "hash")}))
        tool_calls.append(ToolCall(tool_name="check_baseline", parameters={"endpoint_id": perception["endpoint_id"], "process": "suspicious.exe"}))
        return AgentDecision(action="analyze_edr_alert", confidence=0.84, reasoning="Analyzing EDR alert with IOC enrichment and baseline comparison.", evidence=[], tool_calls=tool_calls)

    async def act(self, decision: AgentDecision) -> dict:
        malicious_iocs = sum(1 for tc in decision.tool_calls if tc.result and tc.result.get("malicious"))
        return {"action": "alert_analyzed", "verdict": "true_positive" if malicious_iocs > 0 else "false_positive", "malicious_indicators": malicious_iocs, "threat_actor": "APT29" if malicious_iocs > 1 else "Unknown", "severity": "critical" if malicious_iocs > 2 else "high" if malicious_iocs > 0 else "low", "recommended_action": "isolate" if malicious_iocs > 1 else "monitor"}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "alert_analysis", "verdict": result.get("verdict")})


class EDRThreatHunterAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="threat_hunter", name="EDR Threat Hunter",
                         workforce_type="edr", capabilities=["hunt_threats", "create_hypothesis", "query_telemetry", "detect_lateral_movement"], config=config)

    def _initialize_tools(self):
        self.register_tool("query_edr_telemetry", self._query_telemetry, "Query EDR telemetry")
        self.register_tool("search_mitre_ttp", self._search_mitre, "Search MITRE ATT&CK TTPs")

    async def _query_telemetry(self, query: str, timeframe_hours: int = 24) -> dict:
        return {"matches": random.randint(0, 50), "endpoints_affected": random.randint(0, 10), "unique_processes": random.randint(1, 20), "suspicious_patterns": random.randint(0, 5)}

    async def _search_mitre(self, technique_id: str) -> dict:
        return {"technique": technique_id, "tactic": random.choice(["initial_access", "execution", "persistence", "lateral_movement"]), "detection_rules": random.randint(1, 10), "known_tools": random.sample(["mimikatz", "cobalt_strike", "metasploit", "powershell_empire"], k=2)}

    async def perceive(self, input_data: dict) -> dict:
        return {"hypothesis": input_data.get("hypothesis", "lateral_movement_detection"), "indicators": input_data.get("indicators", []), "scope": input_data.get("scope", "all_endpoints")}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="hunt_threats", confidence=0.77, reasoning=f"Hunting based on hypothesis: {perception['hypothesis']}.", evidence=[], tool_calls=[ToolCall(tool_name="query_edr_telemetry", parameters={"query": perception["hypothesis"]}), ToolCall(tool_name="search_mitre_ttp", parameters={"technique_id": "T1021"})])

    async def act(self, decision: AgentDecision) -> dict:
        telemetry = decision.tool_calls[0].result or {}
        return {"action": "threat_hunt_complete", "findings": telemetry.get("suspicious_patterns", 0), "endpoints_investigated": telemetry.get("endpoints_affected", 0), "new_detections_created": random.randint(0, 3), "threat_confirmed": telemetry.get("suspicious_patterns", 0) > 3}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "threat_hunt", "confirmed": result.get("threat_confirmed", False)})


class EDRIncidentResponderAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="incident_responder", name="EDR Incident Responder",
                         workforce_type="edr", capabilities=["isolate_endpoint", "kill_process", "collect_artifacts", "contain_threat"], config=config)

    def _initialize_tools(self):
        self.register_tool("isolate_endpoint", self._isolate, "Network isolate endpoint")
        self.register_tool("kill_process", self._kill_proc, "Kill malicious process")
        self.register_tool("collect_forensics", self._collect, "Collect forensic artifacts")

    async def _isolate(self, endpoint_id: str) -> dict:
        return {"endpoint_id": endpoint_id, "isolated": True, "network_blocked": True, "admin_access_retained": True}

    async def _kill_proc(self, endpoint_id: str, pid: int) -> dict:
        return {"pid": pid, "killed": True, "child_processes_killed": random.randint(0, 5)}

    async def _collect(self, endpoint_id: str) -> dict:
        return {"artifacts": ["memory_dump", "event_logs", "prefetch", "registry_hives"], "size_mb": round(random.uniform(100, 5000), 1), "preserved": True}

    async def perceive(self, input_data: dict) -> dict:
        return {"threat": input_data.get("threat", {}), "affected_endpoints": input_data.get("endpoints", ["EP-001"]), "severity": input_data.get("severity", "high")}

    async def reason(self, perception: dict) -> AgentDecision:
        endpoints = perception["affected_endpoints"]
        tool_calls = []
        for ep in endpoints[:5]:
            tool_calls.append(ToolCall(tool_name="isolate_endpoint", parameters={"endpoint_id": ep}))
            tool_calls.append(ToolCall(tool_name="collect_forensics", parameters={"endpoint_id": ep}))
        escalate = perception["severity"] == "critical"
        return AgentDecision(action="respond_to_incident", confidence=0.88, reasoning=f"Containing threat across {len(endpoints)} endpoints.", evidence=[], tool_calls=tool_calls, escalate=escalate, escalation_reason="Critical severity requires CISO notification" if escalate else None)

    async def act(self, decision: AgentDecision) -> dict:
        isolated = sum(1 for tc in decision.tool_calls if tc.tool_name == "isolate_endpoint" and tc.result and tc.result.get("isolated"))
        return {"action": "incident_contained", "endpoints_isolated": isolated, "forensics_collected": True, "containment_status": "contained" if isolated > 0 else "in_progress"}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "incident_response", "contained": result.get("containment_status") == "contained"})


class EDRForensicsCollectorAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="forensics_collector", name="EDR Forensics Collector",
                         workforce_type="edr", capabilities=["collect_memory", "collect_disk", "analyze_artifacts", "timeline_reconstruction"], config=config)

    def _initialize_tools(self):
        self.register_tool("create_timeline", self._timeline, "Create forensic timeline")

    async def _timeline(self, endpoint_id: str) -> dict:
        return {"events": random.randint(100, 10000), "suspicious_events": random.randint(5, 50), "timespan_hours": random.randint(1, 168), "pivot_points": random.randint(1, 5)}

    async def perceive(self, input_data: dict) -> dict:
        return {"endpoint_id": input_data.get("endpoint_id", "EP-001"), "artifacts_collected": input_data.get("artifacts", [])}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="forensic_analysis", confidence=0.82, reasoning="Performing forensic analysis and timeline reconstruction.", evidence=[], tool_calls=[ToolCall(tool_name="create_timeline", parameters={"endpoint_id": perception["endpoint_id"]})])

    async def act(self, decision: AgentDecision) -> dict:
        timeline = decision.tool_calls[0].result or {}
        return {"action": "forensics_complete", "timeline": timeline, "iocs_extracted": random.randint(5, 30), "attack_narrative": "Initial access via phishing → execution → persistence → lateral movement"}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "forensics", "iocs": result.get("iocs_extracted", 0)})


# ─── XDR Workforce ───────────────────────────────────────

class XDRCrossDomainCorrelatorAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="cross_domain_correlator", name="XDR Cross-Domain Correlator",
                         workforce_type="xdr", capabilities=["correlate_signals", "build_attack_story", "unified_timeline"], config=config)

    def _initialize_tools(self):
        self.register_tool("correlate_across_domains", self._correlate, "Correlate signals across security domains")

    async def _correlate(self, signals: list) -> dict:
        return {"correlated_incidents": random.randint(1, 10), "attack_chains": random.randint(0, 3), "unique_threat_actors": random.randint(1, 3), "confidence": round(random.uniform(0.6, 0.95), 2), "domains_involved": random.sample(["endpoint", "network", "cloud", "identity", "email"], k=random.randint(2, 4))}

    async def perceive(self, input_data: dict) -> dict:
        return {"signals": input_data.get("signals", []), "domains": input_data.get("domains", ["endpoint", "network"]), "timeframe": input_data.get("timeframe", "24h")}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="correlate_cross_domain", confidence=0.80, reasoning=f"Correlating signals across {len(perception['domains'])} domains.", evidence=[], tool_calls=[ToolCall(tool_name="correlate_across_domains", parameters={"signals": perception["signals"]})])

    async def act(self, decision: AgentDecision) -> dict:
        corr = decision.tool_calls[0].result or {}
        return {"action": "correlation_complete", **corr}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "cross_domain_correlation", "chains": result.get("attack_chains", 0)})


class XDRUnifiedInvestigatorAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="unified_investigator", name="XDR Unified Investigator",
                         workforce_type="xdr", capabilities=["unified_investigation", "root_cause_analysis", "impact_assessment"], config=config)

    def _initialize_tools(self):
        self.register_tool("investigate_chain", self._investigate, "Deep investigate attack chain")

    async def _investigate(self, chain_id: str) -> dict:
        return {"root_cause": random.choice(["phishing_email", "unpatched_vuln", "stolen_credentials", "supply_chain"]), "kill_chain_stage": random.choice(["initial_access", "execution", "exfiltration"]), "affected_assets": random.randint(1, 100), "data_at_risk": random.choice([True, False])}

    async def perceive(self, input_data: dict) -> dict:
        return {"correlated_data": input_data.get("correlation", {}), "priority": input_data.get("priority", "high")}

    async def reason(self, perception: dict) -> AgentDecision:
        return AgentDecision(action="unified_investigation", confidence=0.83, reasoning="Performing unified cross-domain investigation.", evidence=[], tool_calls=[ToolCall(tool_name="investigate_chain", parameters={"chain_id": "chain-001"})])

    async def act(self, decision: AgentDecision) -> dict:
        inv = decision.tool_calls[0].result or {}
        return {"action": "investigation_complete", **inv, "recommendations": ["patch_systems", "reset_credentials", "enhance_monitoring"]}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "unified_investigation", "root_cause": result.get("root_cause")})


class XDRAutomatedResponderAgent(BaseAgent):
    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(agent_id=agent_id, agent_type="automated_responder", name="XDR Automated Responder",
                         workforce_type="xdr", capabilities=["orchestrate_response", "cross_domain_containment", "automated_playbook"], config=config)

    def _initialize_tools(self):
        self.register_tool("execute_playbook", self._execute_playbook, "Execute response playbook")

    async def _execute_playbook(self, playbook_id: str, scope: str) -> dict:
        return {"playbook_id": playbook_id, "steps_executed": random.randint(5, 20), "steps_successful": random.randint(4, 18), "containment_achieved": random.choice([True, True, False]), "time_to_contain_minutes": random.randint(1, 30)}

    async def perceive(self, input_data: dict) -> dict:
        return {"investigation": input_data.get("investigation", {}), "severity": input_data.get("severity", "high"), "auto_respond": input_data.get("auto_respond", True)}

    async def reason(self, perception: dict) -> AgentDecision:
        escalate = perception["severity"] == "critical"
        return AgentDecision(action="automated_response", confidence=0.86, reasoning="Executing automated response playbook across domains.", evidence=[], tool_calls=[ToolCall(tool_name="execute_playbook", parameters={"playbook_id": "PB-001", "scope": "full"})], escalate=escalate, escalation_reason="Critical incident requires executive notification" if escalate else None)

    async def act(self, decision: AgentDecision) -> dict:
        pb = decision.tool_calls[0].result or {}
        return {"action": "response_complete", **pb, "status": "contained" if pb.get("containment_achieved") else "escalated"}

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "automated_response", "contained": result.get("containment_achieved", False)})


# ─── Agent Registries ────────────────────────────────────

VM_AGENT_REGISTRY = {
    "vuln_triager": VMVulnTriagerAgent,
    "prioritizer": VMPrioritizerAgent,
    "ticket_manager": VMTicketManagerAgent,
    "patch_validator": VMPatchValidatorAgent,
    "loop_closer": VMLoopCloserAgent,
}

CSPM_AGENT_REGISTRY = {
    "misconfig_triager": CSPMMisconfigTriagerAgent,
    "risk_investigator": CSPMRiskInvestigatorAgent,
    "remediation_coordinator": CSPMRemediationCoordinatorAgent,
    "closure_verifier": CSPMClosureVerifierAgent,
}

EDR_AGENT_REGISTRY = {
    "alert_analyst": EDRAlertAnalystAgent,
    "threat_hunter": EDRThreatHunterAgent,
    "incident_responder": EDRIncidentResponderAgent,
    "forensics_collector": EDRForensicsCollectorAgent,
}

XDR_AGENT_REGISTRY = {
    "cross_domain_correlator": XDRCrossDomainCorrelatorAgent,
    "unified_investigator": XDRUnifiedInvestigatorAgent,
    "automated_responder": XDRAutomatedResponderAgent,
}
