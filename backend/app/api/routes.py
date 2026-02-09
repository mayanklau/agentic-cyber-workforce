"""
API Routes — RESTful endpoints for the Agentic Cyber Defense Workforce Platform.
Covers auth, workforces, agents, incidents, billing, knowledge graph, and dashboard.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect, status
import structlog

from app.core.config import get_settings, WORKFORCE_TYPES
from app.core.security import (
    TokenPayload,
    create_access_token,
    get_current_user,
    hash_password,
    require_admin,
    verify_password,
)
from app.core.orchestrator import WorkforceOrchestrator
from app.knowledge_graph.engine import SecurityKnowledgeGraph
from app.models.schemas import (
    AgentActionResponse,
    AgentActivityEvent,
    AgentExecuteRequest,
    AgentResponse,
    AgentStatusUpdate,
    AuthResponse,
    BillingOverview,
    BillingUsageResponse,
    DashboardMetrics,
    IncidentCreateRequest,
    IncidentListResponse,
    IncidentResponse,
    KnowledgeGraphQuery,
    KnowledgeGraphResponse,
    LoginRequest,
    OrganizationResponse,
    RegisterRequest,
    UserResponse,
    WorkforceDeployRequest,
    WorkforceListResponse,
    WorkforceResponse,
)

logger = structlog.get_logger(__name__)
settings = get_settings()

# ─── Shared state (in production, use DI container / database) ───────────
orchestrator = WorkforceOrchestrator()
knowledge_graph = SecurityKnowledgeGraph()

# In-memory stores (replace with database in production)
_users: dict[str, dict] = {}
_orgs: dict[str, dict] = {}
_incidents: dict[str, dict] = {}
_billing_records: list[dict] = []
_ws_connections: list[WebSocket] = []


def _seed_demo_data():
    """Seed demo org and user for development."""
    org_id = "org-demo-001"
    user_id = "user-demo-001"
    if org_id not in _orgs:
        _orgs[org_id] = {
            "id": org_id,
            "name": "Demo Security Corp",
            "slug": "demo-security-corp",
            "plan": "enterprise",
            "max_agents": 50,
            "is_active": True,
            "created_at": datetime.now(timezone.utc),
        }
        _users[user_id] = {
            "id": user_id,
            "email": "admin@demo.local",
            "full_name": "Demo Admin",
            "role": "admin",
            "org_id": org_id,
            "is_active": True,
            "password_hash": hash_password("admin1234"),
        }
        # Seed knowledge graph
        knowledge_graph.seed_demo_data()

_seed_demo_data()


# ═══════════════════════════════════════════════════════════
#  AUTH ROUTER
# ═══════════════════════════════════════════════════════════
auth_router = APIRouter(prefix="/auth", tags=["Authentication"])


@auth_router.post("/register", response_model=AuthResponse, status_code=201)
async def register(req: RegisterRequest):
    """Register a new organization and admin user."""
    if any(u["email"] == req.email for u in _users.values()):
        raise HTTPException(status_code=409, detail="Email already registered")

    org_id = f"org-{uuid.uuid4().hex[:12]}"
    user_id = f"user-{uuid.uuid4().hex[:12]}"

    _orgs[org_id] = {
        "id": org_id,
        "name": req.org_name,
        "slug": req.org_name.lower().replace(" ", "-"),
        "plan": "starter",
        "max_agents": 10,
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
    }
    _users[user_id] = {
        "id": user_id,
        "email": req.email,
        "full_name": req.full_name,
        "role": "admin",
        "org_id": org_id,
        "is_active": True,
        "password_hash": hash_password(req.password),
    }

    token = create_access_token(subject=user_id, role="admin", org_id=org_id)
    user_resp = UserResponse(id=user_id, email=req.email, full_name=req.full_name, role="admin", org_id=org_id, is_active=True)
    return AuthResponse(access_token=token, user=user_resp)


@auth_router.post("/login", response_model=AuthResponse)
async def login(req: LoginRequest):
    """Authenticate and return JWT token."""
    user = next((u for u in _users.values() if u["email"] == req.email), None)
    if not user or not verify_password(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(subject=user["id"], role=user["role"], org_id=user["org_id"])
    user_resp = UserResponse(
        id=user["id"], email=user["email"], full_name=user["full_name"],
        role=user["role"], org_id=user["org_id"], is_active=user["is_active"],
    )
    return AuthResponse(access_token=token, user=user_resp)


@auth_router.get("/me", response_model=UserResponse)
async def get_me(current_user: TokenPayload = Depends(get_current_user)):
    """Get current user profile."""
    user = _users.get(current_user.sub)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(
        id=user["id"], email=user["email"], full_name=user["full_name"],
        role=user["role"], org_id=user["org_id"], is_active=user["is_active"],
    )


# ═══════════════════════════════════════════════════════════
#  WORKFORCE ROUTER
# ═══════════════════════════════════════════════════════════
workforce_router = APIRouter(prefix="/workforces", tags=["Workforces"])


@workforce_router.get("/types")
async def list_workforce_types():
    """List all available workforce types with descriptions and pricing."""
    return {
        "workforce_types": [
            {
                "type": wf_key,
                "name": wt["name"],
                "description": wt["description"],
                "agents": wt["agents"],
                "base_cost": wt["base_cost"],
            }
            for wf_key, wt in WORKFORCE_TYPES.items()
        ]
    }


@workforce_router.post("/deploy")
async def deploy_workforce(
    req: WorkforceDeployRequest,
    current_user: TokenPayload = Depends(get_current_user),
):
    """Deploy a new workforce for the current organization."""
    org_id = current_user.org_id or "org-demo-001"
    try:
        result = await orchestrator.deploy_workforce(org_id, req.workforce_type, req.config)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@workforce_router.get("/")
async def list_workforces(current_user: TokenPayload = Depends(get_current_user)):
    """List all deployed workforces for the organization."""
    org_id = current_user.org_id or "org-demo-001"
    all_agents = orchestrator.get_all_agents(org_id)
    # Group by workforce type
    wf_groups: dict[str, list] = {}
    for agent in all_agents:
        wtype = agent.agent_type.split("_")[0] if hasattr(agent, 'agent_type') else "unknown"
        # Use the workforce_type from the orchestrator structure
        for wf_type, wf_agents in orchestrator._workforces.get(org_id, {}).items():
            if agent in wf_agents:
                wtype = wf_type
                break
        wf_groups.setdefault(wtype, []).append(agent)

    workforces = []
    for wtype, agents in wf_groups.items():
        wt = WORKFORCE_TYPES.get(wtype, {})
        workforces.append({
            "workforce_type": wtype,
            "name": wt.get("name", wtype),
            "status": "active",
            "agent_count": len(agents),
            "agents_deployed": [{"id": a.agent_id, "name": a.name, "type": a.agent_type} for a in agents],
            "cost_per_month": wt.get("base_cost", 0),
        })
    return {"workforces": workforces, "total": len(workforces)}


@workforce_router.delete("/{workforce_type}")
async def undeploy_workforce(
    workforce_type: str,
    current_user: TokenPayload = Depends(get_current_user),
):
    """Undeploy a workforce from the organization."""
    org_id = current_user.org_id or "org-demo-001"
    result = await orchestrator.undeploy_workforce(org_id, workforce_type)
    return {"message": f"Workforce '{workforce_type}' undeployed", **result}


# ═══════════════════════════════════════════════════════════
#  AGENT ROUTER
# ═══════════════════════════════════════════════════════════
agent_router = APIRouter(prefix="/agents", tags=["Agents"])


@agent_router.get("/")
async def list_agents(
    workforce_type: Optional[str] = Query(None),
    current_user: TokenPayload = Depends(get_current_user),
):
    """List all deployed agents, optionally filtered by workforce type."""
    org_id = current_user.org_id or "org-demo-001"
    if workforce_type:
        agents = orchestrator.get_workforce_agents(org_id, workforce_type)
        wtype = workforce_type
    else:
        agents = orchestrator.get_all_agents(org_id)
        wtype = None

    result = []
    for agent in agents:
        # Determine workforce type for this agent
        agent_wtype = wtype
        if not agent_wtype:
            for wf_type, wf_agents in orchestrator._workforces.get(org_id, {}).items():
                if agent in wf_agents:
                    agent_wtype = wf_type
                    break

        result.append({
            "id": agent.agent_id,
            "workforce_type": agent_wtype,
            "agent_type": agent.agent_type,
            "name": agent.name,
            "description": agent.description,
            "status": agent.state.value,
            "capabilities": agent.capabilities,
            "metrics": agent.get_metrics(),
            "memory_summary": {
                "working_memory_items": len(agent.memory.working),
                "episodic_memory_items": len(agent.memory.episodic),
                "semantic_memory_items": len(agent.memory.semantic),
                "bead_chain_length": len(agent.memory.bead_chain),
            },
        })
    return {"agents": result, "total": len(result)}


@agent_router.post("/{workforce_type}/{agent_type}/execute")
async def execute_agent(
    workforce_type: str,
    agent_type: str,
    req: AgentExecuteRequest,
    current_user: TokenPayload = Depends(get_current_user),
):
    """Execute a specific agent action."""
    org_id = current_user.org_id or "org-demo-001"
    try:
        # Find the agent by workforce_type and agent_type
        wf_agents = orchestrator.get_workforce_agents(org_id, workforce_type)
        target_agent = next((a for a in wf_agents if a.agent_type == agent_type), None)
        if not target_agent:
            raise HTTPException(status_code=404, detail=f"Agent '{agent_type}' not found in workforce '{workforce_type}'")

        result = await orchestrator.execute_agent(
            agent_id=target_agent.agent_id,
            action_type=req.action_type,
            input_data=req.input_data,
        )

        # Track billing
        _billing_records.append({
            "org_id": org_id,
            "workforce_type": workforce_type,
            "agent_type": agent_type,
            "action_type": req.action_type,
            "cost": settings.BILLING_PER_ACTION_COST,
            "timestamp": datetime.now(timezone.utc),
        })

        # Broadcast via WebSocket
        activity = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "agent_name": target_agent.name,
            "workforce_type": workforce_type,
            "action_type": req.action_type,
            "summary": result.get("action", "completed"),
            "confidence": result.get("confidence", 0),
            "status": result.get("status", "completed"),
        }
        for ws in _ws_connections:
            try:
                await ws.send_json(activity)
            except Exception:
                pass

        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@agent_router.post("/{workforce_type}/pipeline")
async def run_pipeline(
    workforce_type: str,
    req: AgentExecuteRequest,
    current_user: TokenPayload = Depends(get_current_user),
):
    """Run the full agent pipeline for a workforce type."""
    org_id = current_user.org_id or "org-demo-001"
    try:
        results = await orchestrator.execute_workforce_pipeline(
            org_id=org_id,
            workforce_type=workforce_type,
            input_data=req.input_data,
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@agent_router.get("/{workforce_type}/{agent_type}/metrics")
async def get_agent_metrics(
    workforce_type: str,
    agent_type: str,
    current_user: TokenPayload = Depends(get_current_user),
):
    """Get detailed metrics for a specific agent."""
    org_id = current_user.org_id or "org-demo-001"
    wf_agents = orchestrator.get_workforce_agents(org_id, workforce_type)
    agent = next((a for a in wf_agents if a.agent_type == agent_type), None)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"agent": agent.name, "type": agent.agent_type, "metrics": agent.get_metrics()}


# ═══════════════════════════════════════════════════════════
#  INCIDENT ROUTER
# ═══════════════════════════════════════════════════════════
incident_router = APIRouter(prefix="/incidents", tags=["Incidents"])


@incident_router.post("/", response_model=IncidentResponse, status_code=201)
async def create_incident(
    req: IncidentCreateRequest,
    current_user: TokenPayload = Depends(get_current_user),
):
    """Create a new security incident and auto-assign to appropriate workforce."""
    org_id = current_user.org_id or "org-demo-001"
    incident_id = f"inc-{uuid.uuid4().hex[:12]}"
    incident = {
        "id": incident_id,
        "org_id": org_id,
        "title": req.title,
        "description": req.description,
        "severity": req.severity,
        "source": req.source,
        "workforce_type": req.workforce_type,
        "status": "open",
        "assigned_agent_id": None,
        "resolution": {},
        "raw_data": req.raw_data or {},
        "created_at": datetime.now(timezone.utc),
        "resolved_at": None,
        "ttd_seconds": None,
        "ttr_seconds": None,
    }

    # Auto-assign to workforce if deployed
    wf_agents = orchestrator.get_workforce_agents(org_id, req.workforce_type)
    if wf_agents:
        incident["status"] = "assigned"
        incident["assigned_agent_id"] = wf_agents[0].agent_id

    _incidents[incident_id] = incident
    return IncidentResponse(**{k: v for k, v in incident.items() if k != "raw_data"})


@incident_router.get("/", response_model=IncidentListResponse)
async def list_incidents(
    status: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    workforce_type: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: TokenPayload = Depends(get_current_user),
):
    """List incidents with filtering and pagination."""
    org_id = current_user.org_id or "org-demo-001"
    filtered = [i for i in _incidents.values() if i["org_id"] == org_id]
    if status:
        filtered = [i for i in filtered if i["status"] == status]
    if severity:
        filtered = [i for i in filtered if i["severity"] == severity]
    if workforce_type:
        filtered = [i for i in filtered if i["workforce_type"] == workforce_type]

    total = len(filtered)
    start = (page - 1) * per_page
    paginated = filtered[start : start + per_page]
    return IncidentListResponse(
        incidents=[IncidentResponse(**{k: v for k, v in i.items() if k != "raw_data"}) for i in paginated],
        total=total, page=page, per_page=per_page,
    )


@incident_router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(incident_id: str, current_user: TokenPayload = Depends(get_current_user)):
    """Get incident details."""
    incident = _incidents.get(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return IncidentResponse(**{k: v for k, v in incident.items() if k != "raw_data"})


@incident_router.post("/{incident_id}/process")
async def process_incident(
    incident_id: str,
    current_user: TokenPayload = Depends(get_current_user),
):
    """Process an incident through the assigned workforce pipeline."""
    incident = _incidents.get(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    org_id = current_user.org_id or "org-demo-001"
    try:
        results = await orchestrator.execute_workforce_pipeline(
            org_id=org_id,
            workforce_type=incident["workforce_type"],
            input_data={"incident_id": incident_id, **incident.get("raw_data", {})},
        )
        incident["status"] = "processing"
        return {"incident_id": incident_id, "pipeline_results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@incident_router.patch("/{incident_id}/resolve")
async def resolve_incident(
    incident_id: str,
    resolution: dict = {},
    current_user: TokenPayload = Depends(get_current_user),
):
    """Mark incident as resolved."""
    incident = _incidents.get(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    now = datetime.now(timezone.utc)
    incident["status"] = "resolved"
    incident["resolved_at"] = now
    incident["resolution"] = resolution
    if incident["created_at"]:
        incident["ttr_seconds"] = int((now - incident["created_at"]).total_seconds())
    return IncidentResponse(**{k: v for k, v in incident.items() if k != "raw_data"})


# ═══════════════════════════════════════════════════════════
#  BILLING ROUTER
# ═══════════════════════════════════════════════════════════
billing_router = APIRouter(prefix="/billing", tags=["Billing"])


@billing_router.get("/overview")
async def get_billing_overview(current_user: TokenPayload = Depends(get_current_user)):
    """Get billing overview with ROI metrics."""
    org_id = current_user.org_id or "org-demo-001"
    now = datetime.now(timezone.utc)
    period_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    all_agents = orchestrator.get_all_agents(org_id)
    total_agents = len(all_agents)

    # Calculate costs
    org_records = [r for r in _billing_records if r["org_id"] == org_id and r["timestamp"] >= period_start]
    total_actions = len(org_records)
    action_cost = total_actions * settings.BILLING_PER_ACTION_COST

    # Agent subscription costs by workforce
    cost_per_wf: dict[str, float] = {}
    for wf_type, wf_agents in orchestrator._workforces.get(org_id, {}).items():
        wt = WORKFORCE_TYPES.get(wf_type, {})
        cost_per_wf[wf_type] = wt.get("base_cost", 0)
    agent_cost = sum(cost_per_wf.values())
    total_cost = agent_cost + action_cost

    # Human equivalent: avg $85/hr cybersecurity analyst, 160 hrs/month
    human_equivalent = total_agents * 85 * 160
    savings = max(0, human_equivalent - total_cost)
    savings_pct = (savings / max(1, human_equivalent)) * 100

    return {
        "current_period_start": period_start.isoformat(),
        "current_period_end": (period_start + timedelta(days=30)).isoformat(),
        "total_agents": total_agents,
        "total_actions": total_actions,
        "agent_cost_usd": round(agent_cost, 2),
        "action_cost_usd": round(action_cost, 2),
        "total_cost_usd": round(total_cost, 2),
        "human_equivalent_cost_usd": round(human_equivalent, 2),
        "savings_usd": round(savings, 2),
        "savings_percentage": round(savings_pct, 1),
        "cost_per_workforce": cost_per_wf,
    }


@billing_router.get("/usage")
async def get_billing_usage(
    days: int = Query(30, ge=1, le=365),
    current_user: TokenPayload = Depends(get_current_user),
):
    """Get detailed billing usage with history."""
    overview = await get_billing_overview(current_user)
    org_id = current_user.org_id or "org-demo-001"
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    history = [
        {**r, "timestamp": r["timestamp"].isoformat()}
        for r in _billing_records
        if r["org_id"] == org_id and r["timestamp"] >= cutoff
    ]
    return {"overview": overview, "history": history}


# ═══════════════════════════════════════════════════════════
#  KNOWLEDGE GRAPH ROUTER
# ═══════════════════════════════════════════════════════════
kg_router = APIRouter(prefix="/knowledge-graph", tags=["Knowledge Graph"])


@kg_router.post("/query", response_model=KnowledgeGraphResponse)
async def query_knowledge_graph(
    req: KnowledgeGraphQuery,
    current_user: TokenPayload = Depends(get_current_user),
):
    """Query the security knowledge graph."""
    try:
        if req.query_type == "attack_chain":
            result = knowledge_graph.query_attack_chains(req.params)
            chains = result.get("chains", [])
            return KnowledgeGraphResponse(
                nodes=chains,
                edges=[],
                metadata={"query_type": "attack_chain", "chains_found": result.get("total", 0)},
            )

        elif req.query_type == "threat_context":
            result = knowledge_graph.query_threat_context(req.params)
            return KnowledgeGraphResponse(
                nodes=result.get("threat_actors", []),
                edges=[],
                metadata={"ioc_count": result.get("ioc_count", 0), "query_params": req.params},
            )

        elif req.query_type == "asset_risk":
            result = knowledge_graph.query_asset_risk(req.params)
            return KnowledgeGraphResponse(
                nodes=result.get("assets", []),
                edges=[],
                metadata={"total_assets": result.get("total", 0)},
            )

        elif req.query_type == "entity_relations":
            entity_id = req.params.get("entity_id", "")
            result = knowledge_graph.query_entity_relations(entity_id, depth=req.depth)
            return KnowledgeGraphResponse(
                nodes=result.get("nodes", []),
                edges=result.get("edges", []),
                metadata={"entity_id": entity_id, "depth": req.depth},
            )

        else:
            raise HTTPException(status_code=400, detail=f"Unknown query type: {req.query_type}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@kg_router.get("/stats")
async def knowledge_graph_stats(current_user: TokenPayload = Depends(get_current_user)):
    """Get knowledge graph statistics."""
    stats = knowledge_graph.get_stats()
    return stats


@kg_router.get("/nodes")
async def list_kg_nodes(
    entity_type: Optional[str] = Query(None),
    current_user: TokenPayload = Depends(get_current_user),
):
    """List knowledge graph nodes, optionally filtered by type."""
    if entity_type:
        nodes = [n.to_dict() for n in knowledge_graph.get_nodes_by_type(entity_type)]
    else:
        nodes = [n.to_dict() for n in knowledge_graph._nodes.values()]
    return {"nodes": nodes, "total": len(nodes)}


# ═══════════════════════════════════════════════════════════
#  DASHBOARD ROUTER
# ═══════════════════════════════════════════════════════════
dashboard_router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@dashboard_router.get("/metrics")
async def get_dashboard_metrics(current_user: TokenPayload = Depends(get_current_user)):
    """Get real-time dashboard metrics."""
    org_id = current_user.org_id or "org-demo-001"
    all_agents = orchestrator.get_all_agents(org_id)
    org_incidents = [i for i in _incidents.values() if i.get("org_id") == org_id]
    open_incidents = [i for i in org_incidents if i["status"] in ("open", "assigned", "processing")]
    today = datetime.now(timezone.utc).date()
    resolved_today = [i for i in org_incidents if i.get("resolved_at") and i["resolved_at"].date() == today]
    ttrs = [i["ttr_seconds"] for i in org_incidents if i.get("ttr_seconds")]
    mean_ttr = sum(ttrs) / max(1, len(ttrs)) if ttrs else 0

    # Workforce health
    workforce_health = {}
    for wf_type, wf_agents in orchestrator._workforces.get(org_id, {}).items():
        wf_metrics = {"agents": len(wf_agents), "total_actions": 0, "success_rate": 0}
        for agent in wf_agents:
            metrics = agent.get_metrics()
            wf_metrics["total_actions"] += metrics.get("total_actions", 0)
            wf_metrics["success_rate"] = max(wf_metrics["success_rate"], metrics.get("success_rate", 0))
        workforce_health[wf_type] = wf_metrics

    actions_today = len([
        r for r in _billing_records
        if r.get("timestamp", datetime.min.replace(tzinfo=timezone.utc)).date() == today
    ])

    total_agents = len(all_agents)
    active_count = sum(1 for a in all_agents if a.get_metrics().get("total_actions", 0) > 0)

    return {
        "total_workforces": len(workforce_health),
        "total_agents": total_agents,
        "active_agents": active_count or total_agents,
        "total_incidents": len(org_incidents),
        "open_incidents": len(open_incidents),
        "resolved_today": len(resolved_today),
        "mean_ttr_seconds": round(mean_ttr, 1),
        "agent_utilization_pct": round((active_count / max(1, total_agents)) * 100, 1) if total_agents else 0,
        "actions_today": actions_today,
        "cost_savings_pct": 87.5,
        "workforce_health": workforce_health,
    }


# ═══════════════════════════════════════════════════════════
#  WEBSOCKET (real-time agent activity)
# ═══════════════════════════════════════════════════════════
ws_router = APIRouter(tags=["WebSocket"])


@ws_router.websocket("/ws/activity")
async def agent_activity_feed(websocket: WebSocket):
    """WebSocket endpoint for real-time agent activity streaming."""
    await websocket.accept()
    _ws_connections.append(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Client can send ping/pong or filter preferences
    except WebSocketDisconnect:
        _ws_connections.remove(websocket)
    except Exception:
        if websocket in _ws_connections:
            _ws_connections.remove(websocket)


# ═══════════════════════════════════════════════════════════
#  HEALTH ROUTER
# ═══════════════════════════════════════════════════════════
health_router = APIRouter(tags=["Health"])


@health_router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT.value,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@health_router.get("/ready")
async def readiness_check():
    return {"status": "ready", "services": {"api": True, "knowledge_graph": True, "orchestrator": True}}
