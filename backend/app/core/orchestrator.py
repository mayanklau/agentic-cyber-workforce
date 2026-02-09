"""
Agent Orchestrator — manages the lifecycle, coordination, and execution
of all workforce agents across the platform.
"""
from __future__ import annotations

import asyncio
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

import structlog

from app.agents.base import BaseAgent
from app.agents.dlp_workforce import DLP_AGENT_REGISTRY
from app.agents.appsec_workforce import APPSEC_AGENT_REGISTRY
from app.agents.security_workforces import (
    CSPM_AGENT_REGISTRY,
    EDR_AGENT_REGISTRY,
    VM_AGENT_REGISTRY,
    XDR_AGENT_REGISTRY,
)
from app.core.config import WORKFORCE_TYPES

logger = structlog.get_logger(__name__)

# Master registry mapping workforce types to their agent registries
AGENT_REGISTRIES = {
    "dlp": DLP_AGENT_REGISTRY,
    "appsec": APPSEC_AGENT_REGISTRY,
    "vm": VM_AGENT_REGISTRY,
    "cspm": CSPM_AGENT_REGISTRY,
    "edr": EDR_AGENT_REGISTRY,
    "xdr": XDR_AGENT_REGISTRY,
}


class WorkforceOrchestrator:
    """
    Central orchestrator that manages all workforce deployments and agent execution.
    Implements per-organization agent pools, task routing, and cross-workforce coordination.
    """

    def __init__(self):
        self._workforces: dict[str, dict[str, list[BaseAgent]]] = {}  # org_id -> workforce_type -> agents
        self._agent_index: dict[str, BaseAgent] = {}  # agent_id -> agent
        self._execution_history: list[dict] = []
        self._lock = asyncio.Lock()
        logger.info("orchestrator.initialized")

    async def deploy_workforce(
        self,
        org_id: str,
        workforce_type: str,
        config: Optional[dict] = None,
    ) -> dict:
        """Deploy a complete workforce for an organization."""
        if workforce_type not in WORKFORCE_TYPES:
            raise ValueError(f"Unknown workforce type: {workforce_type}")

        async with self._lock:
            if org_id not in self._workforces:
                self._workforces[org_id] = {}

            if workforce_type in self._workforces[org_id]:
                raise ValueError(f"Workforce {workforce_type} already deployed for org {org_id}")

            registry = AGENT_REGISTRIES[workforce_type]
            workforce_config = WORKFORCE_TYPES[workforce_type]
            agents = []

            for agent_type in workforce_config["agents"]:
                if agent_type in registry:
                    agent_id = str(uuid.uuid4())
                    agent_class = registry[agent_type]
                    agent = agent_class(agent_id=agent_id, config=config)
                    agents.append(agent)
                    self._agent_index[agent_id] = agent
                    logger.info("agent.deployed", agent_id=agent_id, type=agent_type, workforce=workforce_type)

            self._workforces[org_id][workforce_type] = agents

        return {
            "org_id": org_id,
            "workforce_type": workforce_type,
            "workforce_name": workforce_config["name"],
            "agents_deployed": len(agents),
            "agents": [
                {
                    "id": a.agent_id,
                    "type": a.agent_type,
                    "name": a.name,
                    "capabilities": a.capabilities,
                    "status": a.state.value,
                }
                for a in agents
            ],
            "deployed_at": datetime.now(timezone.utc).isoformat(),
        }

    async def undeploy_workforce(self, org_id: str, workforce_type: str) -> dict:
        """Remove a workforce deployment."""
        async with self._lock:
            if org_id in self._workforces and workforce_type in self._workforces[org_id]:
                agents = self._workforces[org_id].pop(workforce_type)
                for agent in agents:
                    self._agent_index.pop(agent.agent_id, None)
                return {"removed": True, "agents_removed": len(agents)}
        return {"removed": False, "agents_removed": 0}

    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Get an agent by ID."""
        return self._agent_index.get(agent_id)

    def get_workforce_agents(self, org_id: str, workforce_type: str) -> list[BaseAgent]:
        """Get all agents for a specific workforce."""
        return self._workforces.get(org_id, {}).get(workforce_type, [])

    def get_all_agents(self, org_id: str) -> list[BaseAgent]:
        """Get all agents across all workforces for an org."""
        agents = []
        for workforce_agents in self._workforces.get(org_id, {}).values():
            agents.extend(workforce_agents)
        return agents

    async def execute_agent(
        self,
        agent_id: str,
        action_type: str,
        input_data: dict,
    ) -> dict:
        """Execute a specific agent with given input."""
        agent = self.get_agent(agent_id)
        if not agent:
            raise ValueError(f"Agent not found: {agent_id}")

        logger.info("orchestrator.executing", agent_id=agent_id, action=action_type)
        result = await agent.run(input_data)

        # Record execution
        self._execution_history.append({
            "agent_id": agent_id,
            "action_type": action_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": result.get("status"),
            "duration_ms": result.get("duration_ms"),
        })

        return result

    async def execute_workforce_pipeline(
        self,
        org_id: str,
        workforce_type: str,
        input_data: dict,
    ) -> dict:
        """Execute a full workforce pipeline — sequential agent processing."""
        agents = self.get_workforce_agents(org_id, workforce_type)
        if not agents:
            raise ValueError(f"No agents found for workforce {workforce_type} in org {org_id}")

        pipeline_id = str(uuid.uuid4())
        results = []
        current_data = input_data

        logger.info("pipeline.started", pipeline_id=pipeline_id, workforce=workforce_type, agents=len(agents))

        for agent in agents:
            try:
                result = await agent.run(current_data)
                results.append(result)

                # Pass output to next agent as input
                current_data = {
                    **input_data,
                    "previous_result": result.get("result", {}),
                    "previous_action": result.get("action"),
                    "pipeline_context": results,
                }

                # If agent escalated, break pipeline (human review needed)
                if result.get("escalated"):
                    logger.warn("pipeline.escalated", pipeline_id=pipeline_id, agent=agent.name)
                    break

            except Exception as e:
                logger.error("pipeline.agent_error", pipeline_id=pipeline_id, agent=agent.name, error=str(e))
                results.append({"agent": agent.name, "status": "error", "error": str(e)})
                break

        return {
            "pipeline_id": pipeline_id,
            "workforce_type": workforce_type,
            "agents_executed": len(results),
            "total_agents": len(agents),
            "results": results,
            "final_status": results[-1].get("status") if results else "no_execution",
            "escalated": any(r.get("escalated") for r in results),
            "total_duration_ms": sum(r.get("duration_ms", 0) for r in results),
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }

    def get_dashboard_metrics(self, org_id: str) -> dict:
        """Get aggregated metrics for the dashboard."""
        all_agents = self.get_all_agents(org_id)
        workforces = self._workforces.get(org_id, {})

        total_actions = sum(a.metrics.total_actions for a in all_agents)
        successful = sum(a.metrics.successful_actions for a in all_agents)
        avg_confidence = (
            sum(a.metrics.avg_confidence for a in all_agents) / len(all_agents)
            if all_agents else 0.0
        )

        workforce_health = {}
        for wf_type, agents in workforces.items():
            workforce_health[wf_type] = {
                "agents": len(agents),
                "active": sum(1 for a in agents if a.state.value == "running"),
                "idle": sum(1 for a in agents if a.state.value == "idle"),
                "error": sum(1 for a in agents if a.state.value == "error"),
                "total_actions": sum(a.metrics.total_actions for a in agents),
                "success_rate": (
                    sum(a.metrics.successful_actions for a in agents) /
                    max(sum(a.metrics.total_actions for a in agents), 1)
                ),
            }

        return {
            "total_workforces": len(workforces),
            "total_agents": len(all_agents),
            "active_agents": sum(1 for a in all_agents if a.state.value == "running"),
            "total_actions": total_actions,
            "successful_actions": successful,
            "success_rate": successful / max(total_actions, 1),
            "avg_confidence": round(avg_confidence, 3),
            "workforce_health": workforce_health,
            "recent_executions": self._execution_history[-20:],
        }

    def get_available_workforces(self) -> dict:
        """Get all available workforce types and their configurations."""
        return WORKFORCE_TYPES


# Singleton orchestrator
_orchestrator: Optional[WorkforceOrchestrator] = None


def get_orchestrator() -> WorkforceOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = WorkforceOrchestrator()
    return _orchestrator
