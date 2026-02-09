"""
DLP Agentic Workforce — Agents that create policies, triage incidents,
investigate data leaks, and execute response actions.
"""
from __future__ import annotations

import random
from typing import Optional

import structlog

from app.agents.base import AgentDecision, BaseAgent, ToolCall

logger = structlog.get_logger(__name__)


class DLPPolicyCreatorAgent(BaseAgent):
    """Creates and manages DLP policies based on organizational context."""

    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(
            agent_id=agent_id,
            agent_type="policy_creator",
            name="DLP Policy Creator",
            workforce_type="dlp",
            capabilities=[
                "create_policy", "update_policy", "analyze_data_patterns",
                "classify_data", "suggest_rules", "validate_policy",
            ],
            config=config,
        )

    def _initialize_tools(self):
        self.register_tool("classify_data", self._classify_data, "Classify data sensitivity")
        self.register_tool("create_policy_rule", self._create_policy_rule, "Create a DLP policy rule")
        self.register_tool("validate_policy", self._validate_policy, "Validate policy effectiveness")

    async def _classify_data(self, content_type: str, sample: str = "") -> dict:
        classifications = {
            "pii": {"level": "high", "categories": ["SSN", "credit_card", "email"]},
            "phi": {"level": "critical", "categories": ["medical_record", "diagnosis"]},
            "financial": {"level": "high", "categories": ["account_number", "routing"]},
            "ip": {"level": "critical", "categories": ["source_code", "trade_secret"]},
            "general": {"level": "low", "categories": ["public_info"]},
        }
        return classifications.get(content_type, classifications["general"])

    async def _create_policy_rule(self, rule_type: str, conditions: dict) -> dict:
        return {
            "rule_id": f"DLP-R-{random.randint(1000, 9999)}",
            "type": rule_type,
            "conditions": conditions,
            "status": "draft",
            "effectiveness_score": round(random.uniform(0.7, 0.95), 2),
        }

    async def _validate_policy(self, policy_id: str) -> dict:
        return {
            "policy_id": policy_id,
            "valid": True,
            "coverage_score": round(random.uniform(0.8, 0.98), 2),
            "false_positive_rate": round(random.uniform(0.01, 0.05), 3),
            "recommendations": ["Consider adding regex pattern for EU IBAN numbers"],
        }

    async def perceive(self, input_data: dict) -> dict:
        return {
            "request_type": input_data.get("action", "create_policy"),
            "data_types": input_data.get("data_types", ["pii"]),
            "scope": input_data.get("scope", "organization"),
            "existing_policies": input_data.get("existing_policies", []),
            "compliance_requirements": input_data.get("compliance", ["GDPR", "CCPA"]),
        }

    async def reason(self, perception: dict) -> AgentDecision:
        tool_calls = []
        for dt in perception["data_types"]:
            tool_calls.append(ToolCall(tool_name="classify_data", parameters={"content_type": dt}))

        return AgentDecision(
            action="create_dlp_policy",
            confidence=0.87,
            reasoning=(
                f"Analyzed {len(perception['data_types'])} data types across {perception['scope']} scope. "
                f"Compliance requirements: {', '.join(perception['compliance_requirements'])}. "
                f"Creating policies with data classification and rule generation."
            ),
            evidence=[f"Data type: {dt}" for dt in perception["data_types"]],
            tool_calls=tool_calls,
        )

    async def act(self, decision: AgentDecision) -> dict:
        policies = []
        for tc in decision.tool_calls:
            if tc.result:
                policies.append({
                    "classification": tc.result,
                    "policy_rule": await self._create_policy_rule(
                        "content_inspection",
                        {"data_type": tc.parameters.get("content_type", "general")},
                    ),
                })

        return {
            "action": "policies_created",
            "policies_count": len(policies),
            "policies": policies,
            "status": "draft_ready_for_review",
        }

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({
            "type": "policy_creation",
            "data_types": input_data.get("data_types", []),
            "policies_created": result.get("policies_count", 0),
            "confidence": decision.confidence,
        })
        self.memory.update_pattern("policy_templates", {
            "last_types": input_data.get("data_types", []),
        })


class DLPIncidentTriagerAgent(BaseAgent):
    """Triages DLP incidents by severity, impact, and context."""

    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(
            agent_id=agent_id,
            agent_type="incident_triager",
            name="DLP Incident Triager",
            workforce_type="dlp",
            capabilities=[
                "triage_incident", "assess_severity", "classify_violation",
                "determine_response", "prioritize_queue",
            ],
            config=config,
        )

    def _initialize_tools(self):
        self.register_tool("lookup_user", self._lookup_user, "Look up user context")
        self.register_tool("check_policy", self._check_policy, "Check violated policy details")
        self.register_tool("assess_data_exposure", self._assess_exposure, "Assess data exposure scope")

    async def _lookup_user(self, user_id: str) -> dict:
        return {
            "user_id": user_id,
            "department": random.choice(["Engineering", "Finance", "HR", "Legal"]),
            "risk_score": round(random.uniform(0.1, 0.9), 2),
            "previous_incidents": random.randint(0, 5),
            "access_level": random.choice(["standard", "elevated", "admin"]),
        }

    async def _check_policy(self, policy_id: str) -> dict:
        return {
            "policy_id": policy_id,
            "severity": random.choice(["critical", "high", "medium", "low"]),
            "data_category": random.choice(["PII", "PHI", "Financial", "IP"]),
            "required_response": random.choice(["block", "alert", "log", "quarantine"]),
        }

    async def _assess_exposure(self, incident_id: str) -> dict:
        return {
            "records_exposed": random.randint(1, 10000),
            "data_types": random.sample(["SSN", "email", "credit_card", "medical", "salary"], k=2),
            "destination": random.choice(["external_email", "cloud_storage", "usb", "screenshot"]),
            "reversible": random.choice([True, False]),
        }

    async def perceive(self, input_data: dict) -> dict:
        return {
            "incident_id": input_data.get("incident_id", "unknown"),
            "alert_type": input_data.get("alert_type", "data_exfiltration"),
            "user_id": input_data.get("user_id", "unknown"),
            "policy_violated": input_data.get("policy_id", "unknown"),
            "timestamp": input_data.get("timestamp", ""),
            "raw_alert": input_data.get("raw_data", {}),
        }

    async def reason(self, perception: dict) -> AgentDecision:
        tool_calls = [
            ToolCall(tool_name="lookup_user", parameters={"user_id": perception["user_id"]}),
            ToolCall(tool_name="check_policy", parameters={"policy_id": perception["policy_violated"]}),
            ToolCall(tool_name="assess_data_exposure", parameters={"incident_id": perception["incident_id"]}),
        ]

        return AgentDecision(
            action="triage_dlp_incident",
            confidence=0.82,
            reasoning=(
                f"Triaging DLP incident {perception['incident_id']} of type {perception['alert_type']}. "
                f"Gathering user context, policy details, and exposure assessment to determine severity and response."
            ),
            evidence=[
                f"Alert type: {perception['alert_type']}",
                f"Policy violated: {perception['policy_violated']}",
            ],
            tool_calls=tool_calls,
        )

    async def act(self, decision: AgentDecision) -> dict:
        user_info = decision.tool_calls[0].result or {}
        policy_info = decision.tool_calls[1].result or {}
        exposure = decision.tool_calls[2].result or {}

        severity_score = (
            (user_info.get("risk_score", 0.5) * 0.3)
            + ({"critical": 1.0, "high": 0.75, "medium": 0.5, "low": 0.25}.get(policy_info.get("severity", "medium"), 0.5) * 0.4)
            + (min(exposure.get("records_exposed", 0) / 1000, 1.0) * 0.3)
        )

        if severity_score > 0.8:
            severity = "critical"
        elif severity_score > 0.6:
            severity = "high"
        elif severity_score > 0.3:
            severity = "medium"
        else:
            severity = "low"

        return {
            "action": "incident_triaged",
            "severity": severity,
            "severity_score": round(severity_score, 3),
            "user_context": user_info,
            "policy_context": policy_info,
            "exposure_assessment": exposure,
            "recommended_response": policy_info.get("required_response", "alert"),
            "escalate_to_human": severity_score > 0.85,
            "auto_response_eligible": severity_score < 0.6,
        }

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({
            "type": "incident_triage",
            "severity": result.get("severity"),
            "escalated": result.get("escalate_to_human", False),
            "confidence": decision.confidence,
        })


class DLPLeakInvestigatorAgent(BaseAgent):
    """Investigates potential data leaks by analyzing patterns and context."""

    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(
            agent_id=agent_id,
            agent_type="leak_investigator",
            name="DLP Leak Investigator",
            workforce_type="dlp",
            capabilities=[
                "investigate_leak", "trace_data_flow", "analyze_behavior",
                "gather_evidence", "timeline_reconstruction",
            ],
            config=config,
        )

    def _initialize_tools(self):
        self.register_tool("trace_data_flow", self._trace_flow, "Trace data movement path")
        self.register_tool("analyze_user_behavior", self._analyze_behavior, "Analyze user behavior patterns")
        self.register_tool("gather_evidence", self._gather_evidence, "Collect forensic evidence")

    async def _trace_flow(self, incident_id: str) -> dict:
        return {
            "path": [
                {"step": 1, "location": "database_server", "action": "query", "timestamp": "2024-01-15T10:30:00Z"},
                {"step": 2, "location": "application_server", "action": "export_csv", "timestamp": "2024-01-15T10:35:00Z"},
                {"step": 3, "location": "user_workstation", "action": "download", "timestamp": "2024-01-15T10:36:00Z"},
                {"step": 4, "location": "personal_email", "action": "attachment_sent", "timestamp": "2024-01-15T10:40:00Z"},
            ],
            "data_volume_mb": round(random.uniform(0.1, 500), 1),
        }

    async def _analyze_behavior(self, user_id: str) -> dict:
        return {
            "anomaly_score": round(random.uniform(0.1, 1.0), 2),
            "deviation_factors": random.sample([
                "unusual_access_time", "bulk_download", "new_destination",
                "privilege_escalation", "vpn_bypass",
            ], k=random.randint(1, 3)),
            "baseline_comparison": "significantly_above_normal" if random.random() > 0.5 else "within_normal",
        }

    async def _gather_evidence(self, incident_id: str) -> dict:
        return {
            "evidence_items": [
                {"type": "access_log", "relevance": "high", "preserved": True},
                {"type": "email_header", "relevance": "high", "preserved": True},
                {"type": "file_metadata", "relevance": "medium", "preserved": True},
            ],
            "chain_of_custody": "maintained",
        }

    async def perceive(self, input_data: dict) -> dict:
        return {
            "incident_id": input_data.get("incident_id", "unknown"),
            "triage_result": input_data.get("triage_result", {}),
            "user_id": input_data.get("user_id", "unknown"),
            "initial_indicators": input_data.get("indicators", []),
        }

    async def reason(self, perception: dict) -> AgentDecision:
        tool_calls = [
            ToolCall(tool_name="trace_data_flow", parameters={"incident_id": perception["incident_id"]}),
            ToolCall(tool_name="analyze_user_behavior", parameters={"user_id": perception["user_id"]}),
            ToolCall(tool_name="gather_evidence", parameters={"incident_id": perception["incident_id"]}),
        ]

        return AgentDecision(
            action="investigate_data_leak",
            confidence=0.78,
            reasoning=(
                f"Investigating leak incident {perception['incident_id']}. "
                "Tracing data flow path, analyzing user behavior for anomalies, and gathering forensic evidence."
            ),
            evidence=perception.get("initial_indicators", []),
            tool_calls=tool_calls,
        )

    async def act(self, decision: AgentDecision) -> dict:
        flow = decision.tool_calls[0].result or {}
        behavior = decision.tool_calls[1].result or {}
        evidence = decision.tool_calls[2].result or {}

        is_malicious = behavior.get("anomaly_score", 0) > 0.7

        return {
            "action": "investigation_complete",
            "finding": "confirmed_data_leak" if is_malicious else "potential_policy_violation",
            "data_flow_path": flow.get("path", []),
            "behavior_analysis": behavior,
            "evidence_collected": evidence.get("evidence_items", []),
            "data_volume_mb": flow.get("data_volume_mb", 0),
            "risk_assessment": "high" if is_malicious else "medium",
            "recommended_actions": [
                "revoke_access" if is_malicious else "send_warning",
                "preserve_evidence",
                "notify_compliance" if is_malicious else "log_incident",
            ],
        }

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({
            "type": "leak_investigation",
            "finding": result.get("finding"),
            "risk": result.get("risk_assessment"),
            "confidence": decision.confidence,
        })


class DLPResponseExecutorAgent(BaseAgent):
    """Executes DLP response actions: block, quarantine, notify, remediate."""

    def __init__(self, agent_id: str, config: Optional[dict] = None):
        super().__init__(
            agent_id=agent_id,
            agent_type="response_executor",
            name="DLP Response Executor",
            workforce_type="dlp",
            capabilities=[
                "block_transfer", "quarantine_data", "revoke_access",
                "notify_stakeholders", "apply_remediation", "generate_report",
            ],
            config=config,
        )

    def _initialize_tools(self):
        self.register_tool("execute_block", self._execute_block, "Block data transfer")
        self.register_tool("quarantine_data", self._quarantine, "Quarantine affected data")
        self.register_tool("send_notification", self._notify, "Send notifications")
        self.register_tool("generate_report", self._report, "Generate incident report")

    async def _execute_block(self, target: str, block_type: str) -> dict:
        return {"target": target, "block_type": block_type, "status": "blocked", "effective": True}

    async def _quarantine(self, data_id: str) -> dict:
        return {"data_id": data_id, "status": "quarantined", "location": "secure_vault"}

    async def _notify(self, recipients: list, message: str) -> dict:
        return {"recipients_notified": len(recipients), "delivery_status": "sent"}

    async def _report(self, incident_id: str) -> dict:
        return {
            "report_id": f"RPT-{random.randint(10000, 99999)}",
            "format": "pdf",
            "sections": ["executive_summary", "timeline", "impact", "remediation", "recommendations"],
        }

    async def perceive(self, input_data: dict) -> dict:
        return {
            "incident_id": input_data.get("incident_id", "unknown"),
            "investigation_result": input_data.get("investigation_result", {}),
            "recommended_actions": input_data.get("recommended_actions", []),
            "severity": input_data.get("severity", "medium"),
            "auto_response": input_data.get("auto_response", False),
        }

    async def reason(self, perception: dict) -> AgentDecision:
        actions = perception.get("recommended_actions", ["log_incident"])
        tool_calls = []

        if "revoke_access" in actions or "block_transfer" in actions:
            tool_calls.append(ToolCall(
                tool_name="execute_block",
                parameters={"target": "user_session", "block_type": "immediate"},
            ))
        if "preserve_evidence" in actions:
            tool_calls.append(ToolCall(
                tool_name="quarantine_data",
                parameters={"data_id": perception["incident_id"]},
            ))

        tool_calls.append(ToolCall(
            tool_name="send_notification",
            parameters={"recipients": ["security_team", "compliance"], "message": f"DLP incident {perception['incident_id']} response executed"},
        ))
        tool_calls.append(ToolCall(
            tool_name="generate_report",
            parameters={"incident_id": perception["incident_id"]},
        ))

        escalate = perception["severity"] in ("critical", "high") and not perception.get("auto_response", False)

        return AgentDecision(
            action="execute_dlp_response",
            confidence=0.90,
            reasoning=f"Executing {len(actions)} response actions for {perception['severity']} severity incident.",
            evidence=actions,
            tool_calls=tool_calls,
            escalate=escalate,
            escalation_reason="High severity incident requires human review" if escalate else None,
        )

    async def act(self, decision: AgentDecision) -> dict:
        results = []
        for tc in decision.tool_calls:
            results.append({"tool": tc.tool_name, "result": tc.result, "success": tc.error is None})

        return {
            "action": "response_executed",
            "actions_taken": len(results),
            "results": results,
            "all_successful": all(r["success"] for r in results),
            "incident_status": "contained" if all(r["success"] for r in results) else "partially_contained",
        }

    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        self.memory.add_episode({
            "type": "response_execution",
            "actions_count": result.get("actions_taken", 0),
            "all_successful": result.get("all_successful", False),
            "confidence": decision.confidence,
        })


# Factory function
DLP_AGENT_REGISTRY = {
    "policy_creator": DLPPolicyCreatorAgent,
    "incident_triager": DLPIncidentTriagerAgent,
    "leak_investigator": DLPLeakInvestigatorAgent,
    "response_executor": DLPResponseExecutorAgent,
}
