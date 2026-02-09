# 🛡️ Agentic Cyber Defense Workforce

**The Workforce Investment Pattern — Production-Ready Platform**

> _Pick any security market that relies on human operators. Build agents that automate their work. Charge per-agent instead of per-asset. That's the play._

A full-stack, multi-agent cybersecurity operations platform implementing the **Workforce Investment Pattern** across six security domains. Each workforce contains specialized AI agents that automate security operations, replacing traditional human-in-the-loop with agent-in-the-loop architecture.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    React Dashboard (Port 3000)                  │
│  ┌───────┐ ┌──────────┐ ┌────────┐ ┌───────┐ ┌──────────────┐ │
│  │Command│ │Workforce │ │ Agent  │ │Billing│ │  Knowledge   │ │
│  │Center │ │Management│ │ Fleet  │ │& ROI  │ │  Graph Viz   │ │
│  └───────┘ └──────────┘ └────────┘ └───────┘ └──────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│                    FastAPI Backend (Port 8000)                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Workforce Orchestrator                       │   │
│  │  ┌─────┐ ┌──────┐ ┌────┐ ┌─────┐ ┌─────┐ ┌─────┐      │   │
│  │  │ DLP │ │AppSec│ │ VM │ │CSPM │ │ EDR │ │ XDR │      │   │
│  │  │4 agt│ │4 agt │ │5ag│ │4 agt│ │4 agt│ │3 agt│      │   │
│  │  └─────┘ └──────┘ └────┘ └─────┘ └─────┘ └─────┘      │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌─────────────────┐ ┌──────────────┐ ┌────────────────────┐   │
│  │ Knowledge Graph  │ │ Bead Memory  │ │   Billing Engine   │   │
│  │ (Neo4j/In-mem)   │ │ Attack Chain │ │   Per-Agent Model  │   │
│  └─────────────────┘ └──────────────┘ └────────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│  PostgreSQL │ Redis │ Neo4j │ Celery Workers                    │
└─────────────────────────────────────────────────────────────────┘
```

## 🎯 Six Security Workforces (24 Agents)

| Workforce | Agents | Per-Agent Price | What It Replaces |
|-----------|--------|-----------------|------------------|
| **DLP** | PolicyCreator, IncidentTriager, LeakInvestigator, ResponseExecutor | $299/mo | DLP analysts, data classification teams |
| **AppSec** | FindingTriager, ExploitabilityAssessor, DeveloperGuide, RemediationDriver | $349/mo | Application security engineers |
| **VM** | VulnTriager, RiskPrioritizer, TicketManager, PatchValidator, LoopCloser | $399/mo | Vulnerability management analysts |
| **CSPM** | MisconfigTriager, RiskInvestigator, RemediationGenerator, ComplianceVerifier | $449/mo | Cloud security posture engineers |
| **EDR** | AlertAnalyzer, ThreatHunter, IncidentResponder, ForensicAnalyst | $499/mo | SOC analysts (L1/L2/L3) |
| **XDR** | SignalCorrelator, UnifiedInvestigator, ResponseOrchestrator | $599/mo | Senior security engineers, SOC leads |

## 🧠 Agent Architecture

Every agent implements the **Perceive → Reason → Act → Learn** loop:

```
Input Alert/Finding
        │
        ▼
┌─────────────┐     ┌──────────────────┐
│  PERCEIVE   │────▶│  Working Memory   │
│  (Ingest)   │     │  (Current Task)   │
└─────────────┘     └──────────────────┘
        │
        ▼
┌─────────────┐     ┌──────────────────┐
│   REASON    │◀───▶│  Semantic Memory  │
│  (Analyze)  │     │  (Learned Rules)  │
└─────────────┘     └──────────────────┘
        │
        ▼
┌─────────────┐     ┌──────────────────┐
│    ACT      │────▶│  Episodic Memory  │
│  (Execute)  │     │  (Past Actions)   │
└─────────────┘     └──────────────────┘
        │
        ▼
┌─────────────┐     ┌──────────────────┐
│   LEARN     │────▶│  Bead Chain Mem   │
│  (Update)   │     │  (Attack Chains)  │
└─────────────┘     └──────────────────┘
```

**Bead Memory** — Proprietary memory architecture that links related incidents into attack chain "beads," enabling cross-domain correlation that improves with every processed event.

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+ (for local frontend development)
- Python 3.12+ (for local backend development)

### 1. Clone & Configure
```bash
git clone <repo-url> && cd agentic-cyber-workforce
cp .env.example .env
# Edit .env with your API keys (ANTHROPIC_API_KEY, etc.)
```

### 2. Start with Docker
```bash
make up
# or: docker compose up -d
```

### 3. Access
- **Dashboard**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **Neo4j Browser**: http://localhost:7474

### Local Development
```bash
make setup       # Install all dependencies
make backend     # Start FastAPI with hot reload
make frontend    # Start React dev server
```

## 📁 Project Structure

```
agentic-cyber-workforce/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── base.py              # BaseAgent: perceive/reason/act/learn
│   │   │   ├── dlp_workforce.py     # 4 DLP agents
│   │   │   ├── appsec_workforce.py  # 4 AppSec agents
│   │   │   └── security_workforces.py  # 14 VM/CSPM/EDR/XDR agents
│   │   ├── api/
│   │   │   └── routes.py            # All REST + WebSocket endpoints
│   │   ├── core/
│   │   │   ├── config.py            # Settings & workforce definitions
│   │   │   ├── security.py          # JWT auth, RBAC
│   │   │   └── orchestrator.py      # Agent lifecycle & pipeline execution
│   │   ├── knowledge_graph/
│   │   │   └── engine.py            # Knowledge graph + Bead Memory
│   │   ├── models/
│   │   │   ├── database.py          # SQLAlchemy async models
│   │   │   └── schemas.py           # Pydantic request/response schemas
│   │   └── main.py                  # FastAPI app entry point
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/              # Sidebar, MetricCard, StatusBadge
│   │   ├── hooks/                   # useApi, useWebSocket
│   │   ├── pages/                   # Dashboard, Workforces, Agents, etc.
│   │   ├── utils/                   # API client, constants
│   │   └── App.jsx                  # Router & layout
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── docker-compose.yml
├── Makefile
├── .env.example
└── README.md
```

## 💰 Business Model: Per-Agent Pricing

The disruptive insight: **charge per-agent, not per-asset**.

Traditional security vendors charge per-endpoint, per-user, or per-cloud-account. This model charges for the agents doing the work — aligning cost with value delivered:

- **Base cost**: $299–$599/agent/month (varies by workforce complexity)
- **Per-action cost**: $0.05/action (usage-based component)
- **ROI**: Each agent replaces ~2 human operator positions (~$8,500/mo loaded cost)
- **Typical savings**: 300–400% ROI vs. traditional staffing

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/login` | JWT authentication |
| POST | `/api/v1/auth/register` | User registration |
| GET | `/api/v1/dashboard` | Aggregated metrics |
| GET | `/api/v1/workforces` | List all workforces |
| POST | `/api/v1/workforces/deploy` | Deploy a workforce |
| POST | `/api/v1/agents/{id}/execute` | Execute agent task |
| GET | `/api/v1/agents/{id}/metrics` | Agent performance metrics |
| GET | `/api/v1/incidents` | List incidents |
| GET | `/api/v1/billing` | Billing & ROI data |
| GET | `/api/v1/knowledge-graph/stats` | Graph statistics |
| POST | `/api/v1/knowledge-graph/query` | Query the knowledge graph |
| WS | `/ws/agent-activity` | Real-time agent activity stream |

## 🧪 Tech Stack

**Backend**: FastAPI, SQLAlchemy (async), Pydantic, Celery, structlog
**Frontend**: React 18, Tailwind CSS, Recharts, React Router, Lucide Icons
**Infrastructure**: PostgreSQL, Redis, Neo4j, Nginx, Docker
**AI/ML**: Anthropic Claude, OpenAI, LangChain
**Security**: JWT auth, bcrypt, RBAC, CORS

## 📜 License

Proprietary — All rights reserved.

---

*Built on the thesis: Every security market relying on human operators is ripe for agent-based disruption. The knowledge graph is your moat. Bead Memory is your unfair advantage.*
