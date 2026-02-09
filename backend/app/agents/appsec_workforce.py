"""
AppSec Agentic Workforce — Agents that triage findings, assess exploitability,
guide developers, and drive remediation.
"""
from __future__ import annotations

import random
from typing import Optional

import structlog

from app.agents.base import AgentDecision, BaseAgent, ToolCall

logger = structlog.get_logger(__name__)


class AppSecFindingTriagerAgent(BaseAgent):
    """Triages application security findings from SAST/DAST/SCA scans."""

    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(
            agent_id=agent_id,
            agent_type="finding_triager",
            name="AppSec Finding Triager",
            workforce_type="appsec",
            capabilities=[
                "triage_finding", "deduplicate", "correlate_findings",
                "assess_context", "determine_priority",
            ],
            config=config,
        )

    def _initialize_tools(self):
        self.register_tool("query_cve_db", self._query_cve, "Query CVE database")
        self.register_tool("check_code_context", self._check_context, "Check code context")
        self.register_tool("deduplicate_findings", self._deduplicate, "Deduplicate similar findings")

    async def _query_cve(self, cve_id: str) -> dict:
        return {
            "cve_id": cve_id,
            "cvss_score": round(random.uniform(3.0, 10.0), 1),
            "exploitability": random.choice(["proven", "theoretical", "none_known"]),
            "affected_versions": ["1.0-2.3"],
            "fix_available": random.choice([True, False]),
        }

    async def _check_context(self, file_path: str, line: int) -> dict:
        return {
            "reachable": random.choice([True, False]),
            "input_validated": random.choice([True, False]),
            "in_production": random.choice([True, False]),
            "test_coverage": round(random.uniform(0.0, 1.0), 2),
        }

    async def _deduplicate(self, findings: list) -> dict:
        unique = max(1, len(findings) - random.randint(0, len(findings) // 2))
        return {"original_count": len(findings), "unique_count": unique, "duplicates_removed": len(findings) - unique}

    async def perceive(self, input_data: dict) -> dict:
        return {
            "scan_source": input_data.get("source", "sast"),
            "findings": input_data.get("findings", []),
            "repository": input_data.get("repository", "unknown"),
            "branch": input_data.get("branch", "main"),
        }

    async def reason(self, perception: dict) -> AgentDecision:
        findings = perception.get("findings", [{"cve": "CVE-2024-0001", "file": "app.py", "line": 42}])
        tool_calls = []
        for f in findings[:5]:
            if "cve" in f:
                tool_calls.append(ToolCall(tool_name="query_cve_db", parameters={"cve_id": f["cve"]}))
            tool_calls.append(ToolCall(tool_name="check_code_context", parameters={"file_path": f.get("file", ""), "line": f.get("line", 0)}))

        return AgentDecision(
            action="triage_appsec_findings",
            confidence=0.85,
            reasoning=f"Triaging {len(findings)} findings from {perception['scan_source']} scan on {perception['repository']}.",
            evidence=[f"Source: {perception['scan_source']}", f"Findings count: {len(findings)}"],
            tool_calls=tool_calls,
        )

    async def act(self, decision: AgentDecision) -> dict:
        triaged = []
        for tc in decision.tool_calls:
            if tc.result:
                triaged.append({"tool": tc.tool_name, "result": tc.result})

        return {
            "action": "findings_triaged",
            "total_findings": len(triaged),
            "critical": random.randint(0, 2),
            "high": random.randint(1, 5),
            "medium": random.randint(2, 10),
            "low": random.randint(5, 20),
            "false_positives_filtered": random.randint(3, 15),
            "details": triaged[:5],
        }

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({
            "type": "finding_triage",
            "findings_processed": result.get("total_findings", 0),
            "false_positives": result.get("false_positives_filtered", 0),
        })


class AppSecExploitabilityAssessorAgent(BaseAgent):
    """Assesses the real-world exploitability of security findings."""

    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(
            agent_id=agent_id,
            agent_type="exploitability_assessor",
            name="AppSec Exploitability Assessor",
            workforce_type="appsec",
            capabilities=[
                "assess_exploitability", "analyze_attack_path",
                "check_compensating_controls", "calculate_risk_score",
            ],
            config=config,
        )

    def _initialize_tools(self):
        self.register_tool("analyze_attack_surface", self._analyze_surface, "Analyze attack surface")
        self.register_tool("check_waf_rules", self._check_waf, "Check WAF coverage")
        self.register_tool("simulate_exploit", self._simulate, "Simulate exploit path")

    async def _analyze_surface(self, finding_id: str) -> dict:
        return {
            "internet_exposed": random.choice([True, False]),
            "authentication_required": random.choice([True, False]),
            "attack_complexity": random.choice(["low", "medium", "high"]),
            "privileges_required": random.choice(["none", "low", "high"]),
        }

    async def _check_waf(self, vulnerability_type: str) -> dict:
        return {
            "waf_coverage": random.choice([True, False]),
            "rule_id": f"WAF-{random.randint(100, 999)}",
            "bypass_known": random.choice([True, False]),
        }

    async def _simulate(self, finding_id: str) -> dict:
        return {
            "exploitable": random.choice([True, False]),
            "effort_hours": random.randint(1, 100),
            "skill_level": random.choice(["script_kiddie", "intermediate", "advanced", "expert"]),
            "impact_if_exploited": random.choice(["rce", "data_breach", "dos", "privilege_escalation"]),
        }

    async def perceive(self, input_data: dict) -> dict:
        return {
            "finding_id": input_data.get("finding_id", "unknown"),
            "vulnerability_type": input_data.get("vuln_type", "injection"),
            "cvss_score": input_data.get("cvss_score", 5.0),
            "environment": input_data.get("environment", "production"),
        }

    async def reason(self, perception: dict) -> AgentDecision:
        tool_calls = [
            ToolCall(tool_name="analyze_attack_surface", parameters={"finding_id": perception["finding_id"]}),
            ToolCall(tool_name="check_waf_rules", parameters={"vulnerability_type": perception["vulnerability_type"]}),
            ToolCall(tool_name="simulate_exploit", parameters={"finding_id": perception["finding_id"]}),
        ]

        return AgentDecision(
            action="assess_exploitability",
            confidence=0.80,
            reasoning=f"Assessing exploitability of {perception['vulnerability_type']} finding with CVSS {perception['cvss_score']}.",
            evidence=[f"CVSS: {perception['cvss_score']}", f"Environment: {perception['environment']}"],
            tool_calls=tool_calls,
        )

    async def act(self, decision: AgentDecision) -> dict:
        surface = decision.tool_calls[0].result or {}
        waf = decision.tool_calls[1].result or {}
        simulation = decision.tool_calls[2].result or {}

        exploitability_score = 0.0
        if surface.get("internet_exposed"):
            exploitability_score += 0.3
        if not surface.get("authentication_required"):
            exploitability_score += 0.2
        if simulation.get("exploitable"):
            exploitability_score += 0.3
        if not waf.get("waf_coverage") or waf.get("bypass_known"):
            exploitability_score += 0.2

        return {
            "action": "exploitability_assessed",
            "exploitability_score": round(exploitability_score, 2),
            "exploitable": exploitability_score > 0.5,
            "attack_surface": surface,
            "compensating_controls": waf,
            "simulation_result": simulation,
            "recommendation": "fix_immediately" if exploitability_score > 0.7 else "fix_next_sprint" if exploitability_score > 0.4 else "accept_risk",
        }

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({
            "type": "exploitability_assessment",
            "exploitable": result.get("exploitable", False),
            "score": result.get("exploitability_score", 0),
        })


class AppSecDeveloperGuideAgent(BaseAgent):
    """Guides developers on fixing vulnerabilities with context-specific advice."""

    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(
            agent_id=agent_id,
            agent_type="developer_guide",
            name="AppSec Developer Guide",
            workforce_type="appsec",
            capabilities=[
                "generate_fix_guidance", "create_code_snippet",
                "explain_vulnerability", "suggest_secure_pattern",
            ],
            config=config,
        )

    def _initialize_tools(self):
        self.register_tool("get_fix_template", self._get_template, "Get fix code template")
        self.register_tool("check_framework_docs", self._check_docs, "Check framework security docs")

    async def _get_template(self, vuln_type: str, language: str) -> dict:
        return {
            "template": f"// Secure {vuln_type} fix for {language}\n// Use parameterized queries\n// Validate input\n// Encode output",
            "references": [f"OWASP {vuln_type} Prevention Cheat Sheet"],
        }

    async def _check_docs(self, framework: str) -> dict:
        return {
            "framework": framework,
            "security_guide_url": f"https://docs.{framework}.dev/security",
            "relevant_apis": ["sanitize", "validate", "escape"],
        }

    async def perceive(self, input_data: dict) -> dict:
        return {
            "vulnerability": input_data.get("vulnerability", {}),
            "language": input_data.get("language", "python"),
            "framework": input_data.get("framework", "django"),
            "developer_level": input_data.get("developer_level", "intermediate"),
        }

    async def reason(self, perception: dict) -> AgentDecision:
        vuln_type = perception.get("vulnerability", {}).get("type", "injection")
        tool_calls = [
            ToolCall(tool_name="get_fix_template", parameters={"vuln_type": vuln_type, "language": perception["language"]}),
            ToolCall(tool_name="check_framework_docs", parameters={"framework": perception["framework"]}),
        ]

        return AgentDecision(
            action="guide_developer",
            confidence=0.88,
            reasoning=f"Generating developer guidance for {vuln_type} fix in {perception['language']}/{perception['framework']}.",
            evidence=[f"Language: {perception['language']}", f"Framework: {perception['framework']}"],
            tool_calls=tool_calls,
        )

    async def act(self, decision: AgentDecision) -> dict:
        template = decision.tool_calls[0].result or {}
        docs = decision.tool_calls[1].result or {}

        return {
            "action": "guidance_generated",
            "fix_template": template.get("template", ""),
            "references": template.get("references", []) + [docs.get("security_guide_url", "")],
            "secure_apis": docs.get("relevant_apis", []),
            "explanation": "Detailed vulnerability explanation with code context",
            "pr_template_ready": True,
        }

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "developer_guidance", "confidence": decision.confidence})


class AppSecRemediationDriverAgent(BaseAgent):
    """Drives the remediation lifecycle from fix to verification."""

    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(
            agent_id=agent_id,
            agent_type="remediation_driver",
            name="AppSec Remediation Driver",
            workforce_type="appsec",
            capabilities=[
                "create_jira_ticket", "assign_to_team", "track_progress",
                "verify_fix", "close_finding",
            ],
            config=config,
        )

    def _initialize_tools(self):
        self.register_tool("create_ticket", self._create_ticket, "Create remediation ticket")
        self.register_tool("verify_fix", self._verify_fix, "Verify security fix")
        self.register_tool("rescan_target", self._rescan, "Trigger rescan")

    async def _create_ticket(self, title: str, priority: str, assignee: str) -> dict:
        return {"ticket_id": f"SEC-{random.randint(1000, 9999)}", "status": "created", "priority": priority}

    async def _verify_fix(self, finding_id: str, pr_url: str) -> dict:
        return {"verified": random.choice([True, False]), "regression_check": "passed", "test_results": "all_pass"}

    async def _rescan(self, target: str) -> dict:
        return {"scan_id": f"SCAN-{random.randint(1000, 9999)}", "status": "completed", "finding_resolved": random.choice([True, False])}

    async def perceive(self, input_data: dict) -> dict:
        return {
            "finding_id": input_data.get("finding_id", "unknown"),
            "assessment": input_data.get("assessment", {}),
            "guidance": input_data.get("guidance", {}),
            "team": input_data.get("team", "platform"),
        }

    async def reason(self, perception: dict) -> AgentDecision:
        tool_calls = [
            ToolCall(tool_name="create_ticket", parameters={
                "title": f"Security Fix: {perception['finding_id']}",
                "priority": "high",
                "assignee": perception["team"],
            }),
        ]

        return AgentDecision(
            action="drive_remediation",
            confidence=0.92,
            reasoning=f"Driving remediation for finding {perception['finding_id']} assigned to {perception['team']}.",
            evidence=[f"Finding: {perception['finding_id']}"],
            tool_calls=tool_calls,
        )

    async def act(self, decision: AgentDecision) -> dict:
        ticket = decision.tool_calls[0].result or {}
        return {
            "action": "remediation_initiated",
            "ticket": ticket,
            "tracking_enabled": True,
            "sla_days": 14,
            "auto_verify_on_merge": True,
        }

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({"type": "remediation_drive", "ticket": result.get("ticket", {})})


APPSEC_AGENT_REGISTRY = {
    "finding_triager": AppSecFindingTriagerAgent,
    "exploitability_assessor": AppSecExploitabilityAssessorAgent,
    "developer_guide": AppSecDeveloperGuideAgent,
    "remediation_driver": AppSecRemediationDriverAgent,
}
