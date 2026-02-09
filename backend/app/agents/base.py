"""
Base Agent Framework — foundation for all workforce agents.

Implements the core agent lifecycle: perceive → reason → act → learn
with built-in memory management, tool execution, and observability.
"""
from __future__ import annotations

import asyncio
import time
import uuid
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

import structlog
from pydantic import BaseModel, Field

logger = structlog.get_logger(__name__)


class AgentState(str, Enum):
    INITIALIZING = "initializing"
    IDLE = "idle"
    PERCEIVING = "perceiving"
    REASONING = "reasoning"
    ACTING = "acting"
    LEARNING = "learning"
    ERROR = "error"
    TERMINATED = "terminated"


class ToolCall(BaseModel):
    """Represents a tool invocation by an agent."""
    tool_name: str
    parameters: dict = Field(default_factory=dict)
    result: Optional[Any] = None
    error: Optional[str] = None
    duration_ms: int = 0


class AgentDecision(BaseModel):
    """Structured output of agent reasoning."""
    action: str
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
    evidence: list[str] = Field(default_factory=list)
    tool_calls: list[ToolCall] = Field(default_factory=list)
    escalate: bool = False
    escalation_reason: Optional[str] = None


class AgentMemory(BaseModel):
    """Agent's working and long-term memory."""
    working: dict = Field(default_factory=dict)  # Current task context
    episodic: list[dict] = Field(default_factory=list)  # Recent experiences
    semantic: dict = Field(default_factory=dict)  # Learned patterns
    bead_chain: list[str] = Field(default_factory=list)  # Bead Memory chain IDs

    def add_episode(self, episode: dict, max_episodes: int = 100):
        self.episodic.append({
            **episode,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        if len(self.episodic) > max_episodes:
            self.episodic = self.episodic[-max_episodes:]

    def update_pattern(self, pattern_key: str, pattern_data: dict):
        if pattern_key not in self.semantic:
            self.semantic[pattern_key] = {"count": 0, "data": {}}
        self.semantic[pattern_key]["count"] += 1
        self.semantic[pattern_key]["data"].update(pattern_data)


class AgentMetrics(BaseModel):
    """Runtime performance metrics."""
    total_actions: int = 0
    successful_actions: int = 0
    failed_actions: int = 0
    total_reasoning_ms: int = 0
    avg_confidence: float = 0.0
    escalation_rate: float = 0.0
    last_action_at: Optional[str] = None

    def record_action(self, success: bool, confidence: float, duration_ms: int, escalated: bool):
        self.total_actions += 1
        if success:
            self.successful_actions += 1
        else:
            self.failed_actions += 1
        self.total_reasoning_ms += duration_ms
        # Running average
        self.avg_confidence = (
            (self.avg_confidence * (self.total_actions - 1) + confidence) / self.total_actions
        )
        if escalated:
            escalated_count = int(self.escalation_rate * (self.total_actions - 1)) + 1
            self.escalation_rate = escalated_count / self.total_actions
        self.last_action_at = datetime.now(timezone.utc).isoformat()


class BaseAgent(ABC):
    """
    Abstract base agent implementing the Perceive → Reason → Act → Learn loop.
    All workforce agents inherit from this class.
    """

    def __init__(
        self,
        agent_id: str,
        agent_type: str,
        name: str,
        workforce_type: str,
        capabilities: list[str],
        config: Optional[dict] = None,
    ):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.name = name
        self.workforce_type = workforce_type
        self.capabilities = capabilities
        self.config = config or {}
        self.state = AgentState.INITIALIZING
        self.memory = AgentMemory()
        self.metrics = AgentMetrics()
        self._tools: dict[str, callable] = {}
        self._initialize_tools()
        self.state = AgentState.IDLE
        logger.info("agent.initialized", agent_id=agent_id, type=agent_type, name=name)

    @property
    def description(self) -> str:
        """Human-readable description of this agent."""
        return f"{self.name} — {self.workforce_type} workforce agent with capabilities: {', '.join(self.capabilities[:3])}"

    def get_metrics(self) -> dict:
        """Return current metrics as a dictionary."""
        return self.metrics.model_dump()

    @abstractmethod
    def _initialize_tools(self):
        """Register tools available to this agent."""
        pass

    @abstractmethod
    async def perceive(self, input_data: dict) -> dict:
        """
        Perception phase: Process and normalize incoming data.
        Extract relevant signals from raw input.
        """
        pass

    @abstractmethod
    async def reason(self, perception: dict) -> AgentDecision:
        """
        Reasoning phase: Analyze perceived data and decide on action.
        Uses memory, knowledge graph, and LLM to form decisions.
        """
        pass

    @abstractmethod
    async def act(self, decision: AgentDecision) -> dict:
        """
        Action phase: Execute the decided action using available tools.
        Returns action results.
        """
        pass

    @abstractmethod
    async def learn(self, input_data: dict, decision: AgentDecision, result: dict):
        """
        Learning phase: Update memory and patterns based on outcome.
        Feeds back into the knowledge graph.
        """
        pass

    def register_tool(self, name: str, func: callable, description: str = ""):
        """Register a tool that this agent can use."""
        self._tools[name] = {"func": func, "description": description}

    async def execute_tool(self, tool_call: ToolCall) -> ToolCall:
        """Execute a registered tool and capture results."""
        if tool_call.tool_name not in self._tools:
            tool_call.error = f"Unknown tool: {tool_call.tool_name}"
            return tool_call

        start = time.time()
        try:
            func = self._tools[tool_call.tool_name]["func"]
            if asyncio.iscoroutinefunction(func):
                tool_call.result = await func(**tool_call.parameters)
            else:
                tool_call.result = func(**tool_call.parameters)
        except Exception as e:
            tool_call.error = str(e)
            logger.error("agent.tool_error", agent_id=self.agent_id, tool=tool_call.tool_name, error=str(e))
        finally:
            tool_call.duration_ms = int((time.time() - start) * 1000)
        return tool_call

    async def run(self, input_data: dict) -> dict:
        """
        Execute the full agent loop: Perceive → Reason → Act → Learn.
        Returns structured result with metrics.
        """
        start_time = time.time()
        action_id = str(uuid.uuid4())

        try:
            # Phase 1: Perceive
            self.state = AgentState.PERCEIVING
            logger.info("agent.perceiving", agent_id=self.agent_id, action_id=action_id)
            perception = await self.perceive(input_data)

            # Phase 2: Reason
            self.state = AgentState.REASONING
            logger.info("agent.reasoning", agent_id=self.agent_id, action_id=action_id)
            decision = await self.reason(perception)

            # Execute any tool calls from reasoning
            for i, tool_call in enumerate(decision.tool_calls):
                decision.tool_calls[i] = await self.execute_tool(tool_call)

            # Phase 3: Act
            self.state = AgentState.ACTING
            logger.info("agent.acting", agent_id=self.agent_id, action=decision.action, confidence=decision.confidence)
            result = await self.act(decision)

            # Phase 4: Learn
            self.state = AgentState.LEARNING
            await self.learn(input_data, decision, result)

            duration_ms = int((time.time() - start_time) * 1000)
            self.metrics.record_action(
                success=True,
                confidence=decision.confidence,
                duration_ms=duration_ms,
                escalated=decision.escalate,
            )

            self.state = AgentState.IDLE

            return {
                "action_id": action_id,
                "agent_id": self.agent_id,
                "agent_name": self.name,
                "workforce_type": self.workforce_type,
                "action": decision.action,
                "reasoning": decision.reasoning,
                "confidence": decision.confidence,
                "result": result,
                "escalated": decision.escalate,
                "escalation_reason": decision.escalation_reason,
                "duration_ms": duration_ms,
                "tool_calls": [tc.model_dump() for tc in decision.tool_calls],
                "status": "completed",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            self.state = AgentState.ERROR
            self.metrics.record_action(success=False, confidence=0.0, duration_ms=duration_ms, escalated=False)
            logger.error("agent.execution_error", agent_id=self.agent_id, error=str(e))

            return {
                "action_id": action_id,
                "agent_id": self.agent_id,
                "agent_name": self.name,
                "workforce_type": self.workforce_type,
                "action": "error",
                "reasoning": f"Agent encountered an error: {str(e)}",
                "confidence": 0.0,
                "result": {"error": str(e)},
                "escalated": True,
                "escalation_reason": f"Agent error: {str(e)}",
                "duration_ms": duration_ms,
                "tool_calls": [],
                "status": "error",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

    def get_status(self) -> dict:
        """Get current agent status and metrics."""
        return {
            "agent_id": self.agent_id,
            "agent_type": self.agent_type,
            "name": self.name,
            "workforce_type": self.workforce_type,
            "state": self.state.value,
            "capabilities": self.capabilities,
            "metrics": self.metrics.model_dump(),
            "memory_size": {
                "working": len(self.memory.working),
                "episodic": len(self.memory.episodic),
                "semantic": len(self.memory.semantic),
                "bead_chain": len(self.memory.bead_chain),
            },
        }
