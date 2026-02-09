"""
Pydantic schemas for API request/response serialization.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, EmailStr, Field


# ─── Auth Schemas ────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str = Field(..., min_length=5)
    password: str = Field(..., min_length=8)


class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=5)
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2)
    org_name: str = Field(..., min_length=2)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ─── User Schemas ────────────────────────────────────────

class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    org_id: str
    is_active: bool

    class Config:
        from_attributes = True


# ─── Organization Schemas ────────────────────────────────

class OrganizationResponse(BaseModel):
    id: str
    name: str
    slug: str
    plan: str
    max_agents: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Workforce Schemas ───────────────────────────────────

class WorkforceDeployRequest(BaseModel):
    workforce_type: str = Field(..., pattern="^(dlp|appsec|vm|cspm|edr|xdr)$")
    name: Optional[str] = None
    config: Optional[dict] = Field(default_factory=dict)


class WorkforceResponse(BaseModel):
    id: str
    org_id: str
    workforce_type: str
    name: str
    is_active: bool
    config: dict
    deployed_at: datetime
    last_activity: Optional[datetime]
    agents: list[AgentResponse] = []

    class Config:
        from_attributes = True


class WorkforceListResponse(BaseModel):
    workforces: list[WorkforceResponse]
    total: int


# ─── Agent Schemas ───────────────────────────────────────

class AgentResponse(BaseModel):
    id: str
    workforce_id: str
    agent_type: str
    name: str
    status: str
    capabilities: dict
    metrics: dict
    last_heartbeat: Optional[datetime]
    created_at: datetime
    error_count: int

    class Config:
        from_attributes = True


class AgentExecuteRequest(BaseModel):
    action_type: str = Field(..., pattern="^(triage|investigate|remediate|verify|escalate|report|correlate)$")
    input_data: dict = Field(default_factory=dict)
    priority: str = Field(default="medium", pattern="^(critical|high|medium|low)$")


class AgentActionResponse(BaseModel):
    id: str
    agent_id: str
    action_type: str
    incident_id: Optional[str]
    output_data: dict
    reasoning: Optional[str]
    confidence: float
    duration_ms: int
    status: str
    cost_usd: float
    created_at: datetime

    class Config:
        from_attributes = True


class AgentStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(idle|running|paused|terminated)$")


# ─── Incident Schemas ────────────────────────────────────

class IncidentCreateRequest(BaseModel):
    title: str = Field(..., min_length=5)
    description: Optional[str] = None
    severity: str = Field(default="medium", pattern="^(critical|high|medium|low|info)$")
    source: str = Field(..., min_length=2)
    workforce_type: str = Field(..., pattern="^(dlp|appsec|vm|cspm|edr|xdr)$")
    raw_data: Optional[dict] = Field(default_factory=dict)


class IncidentResponse(BaseModel):
    id: str
    org_id: str
    title: str
    description: Optional[str]
    severity: str
    source: str
    workforce_type: str
    status: str
    assigned_agent_id: Optional[str]
    resolution: dict
    created_at: datetime
    resolved_at: Optional[datetime]
    ttd_seconds: Optional[int]
    ttr_seconds: Optional[int]

    class Config:
        from_attributes = True


class IncidentListResponse(BaseModel):
    incidents: list[IncidentResponse]
    total: int
    page: int
    per_page: int


# ─── Billing Schemas ────────────────────────────────────

class BillingOverview(BaseModel):
    current_period_start: datetime
    current_period_end: datetime
    total_agents: int
    total_actions: int
    agent_cost_usd: float
    action_cost_usd: float
    total_cost_usd: float
    human_equivalent_cost_usd: float
    savings_usd: float
    savings_percentage: float
    cost_per_workforce: dict[str, float]


class BillingUsageResponse(BaseModel):
    overview: BillingOverview
    history: list[dict]


# ─── Knowledge Graph Schemas ─────────────────────────────

class KnowledgeGraphQuery(BaseModel):
    query_type: str = Field(..., pattern="^(attack_chain|entity_relations|threat_context|asset_risk)$")
    params: dict = Field(default_factory=dict)
    depth: int = Field(default=3, ge=1, le=10)


class KnowledgeGraphResponse(BaseModel):
    nodes: list[dict]
    edges: list[dict]
    metadata: dict


# ─── Dashboard Schemas ───────────────────────────────────

class DashboardMetrics(BaseModel):
    total_workforces: int
    total_agents: int
    active_agents: int
    total_incidents: int
    open_incidents: int
    resolved_today: int
    mean_ttr_seconds: float
    agent_utilization_pct: float
    actions_today: int
    cost_savings_pct: float
    workforce_health: dict[str, dict]


class AgentActivityEvent(BaseModel):
    timestamp: datetime
    agent_id: str
    agent_name: str
    workforce_type: str
    action_type: str
    incident_id: Optional[str]
    summary: str
    confidence: float
    status: str
