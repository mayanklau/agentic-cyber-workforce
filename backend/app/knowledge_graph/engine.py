"""
Knowledge Graph Engine — builds and queries the security knowledge graph.
This is the foundation that gives permission to build the moat.

The knowledge graph captures:
- Organizational asset relationships
- Attack chain correlations (Bead Memory)
- Threat actor patterns
- Vulnerability-exploit-asset mappings
- Cross-domain security intelligence
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Optional

import structlog

logger = structlog.get_logger(__name__)


class KnowledgeNode:
    """Represents a node in the security knowledge graph."""

    def __init__(
        self,
        node_id: str,
        node_type: str,
        label: str,
        properties: Optional[dict] = None,
    ):
        self.node_id = node_id
        self.node_type = node_type
        self.label = label
        self.properties = properties or {}
        self.created_at = datetime.now(timezone.utc)

    def to_dict(self) -> dict:
        return {
            "id": self.node_id,
            "type": self.node_type,
            "label": self.label,
            "properties": self.properties,
            "created_at": self.created_at.isoformat(),
        }


class KnowledgeEdge:
    """Represents a relationship in the security knowledge graph."""

    def __init__(
        self,
        edge_id: str,
        source_id: str,
        target_id: str,
        relationship: str,
        properties: Optional[dict] = None,
        weight: float = 1.0,
    ):
        self.edge_id = edge_id
        self.source_id = source_id
        self.target_id = target_id
        self.relationship = relationship
        self.properties = properties or {}
        self.weight = weight
        self.created_at = datetime.now(timezone.utc)

    def to_dict(self) -> dict:
        return {
            "id": self.edge_id,
            "source": self.source_id,
            "target": self.target_id,
            "relationship": self.relationship,
            "properties": self.properties,
            "weight": self.weight,
            "created_at": self.created_at.isoformat(),
        }


class SecurityKnowledgeGraph:
    """
    In-memory security knowledge graph implementation.
    In production, this would be backed by Neo4j.
    
    Supports:
    - Entity management (assets, vulnerabilities, threats, actors)
    - Relationship mapping
    - Attack chain correlation (Bead Memory integration)
    - Pattern detection and querying
    """

    def __init__(self):
        self._nodes: dict[str, KnowledgeNode] = {}
        self._edges: dict[str, KnowledgeEdge] = {}
        self._adjacency: dict[str, list[str]] = {}  # node_id -> [edge_ids]
        self._type_index: dict[str, set[str]] = {}  # node_type -> {node_ids}
        self._initialize_schema()
        logger.info("knowledge_graph.initialized")

    def _initialize_schema(self):
        """Initialize the graph with core security entity types."""
        self._entity_types = {
            "asset": ["hostname", "ip", "os", "criticality", "owner", "environment"],
            "vulnerability": ["cve_id", "cvss", "severity", "description", "patch_available"],
            "threat_actor": ["name", "type", "ttps", "motivation", "country"],
            "incident": ["title", "severity", "status", "workforce_type", "resolution"],
            "ioc": ["value", "type", "confidence", "source", "first_seen"],
            "attack_chain": ["chain_id", "stages", "kill_chain_phase", "confidence"],
            "policy": ["name", "type", "enforcement", "scope"],
            "finding": ["title", "type", "tool", "severity", "status"],
            "cloud_resource": ["provider", "type", "region", "account", "compliant"],
            "user": ["username", "department", "risk_score", "access_level"],
        }

    def add_node(self, node_type: str, label: str, properties: Optional[dict] = None) -> KnowledgeNode:
        """Add a node to the knowledge graph."""
        node_id = str(uuid.uuid4())
        node = KnowledgeNode(node_id, node_type, label, properties)
        self._nodes[node_id] = node

        if node_type not in self._type_index:
            self._type_index[node_type] = set()
        self._type_index[node_type].add(node_id)

        if node_id not in self._adjacency:
            self._adjacency[node_id] = []

        return node

    def add_edge(
        self,
        source_id: str,
        target_id: str,
        relationship: str,
        properties: Optional[dict] = None,
        weight: float = 1.0,
    ) -> Optional[KnowledgeEdge]:
        """Add an edge (relationship) between two nodes."""
        if source_id not in self._nodes or target_id not in self._nodes:
            logger.warning("knowledge_graph.edge_invalid_nodes", source=source_id, target=target_id)
            return None

        edge_id = str(uuid.uuid4())
        edge = KnowledgeEdge(edge_id, source_id, target_id, relationship, properties, weight)
        self._edges[edge_id] = edge
        self._adjacency.setdefault(source_id, []).append(edge_id)
        self._adjacency.setdefault(target_id, []).append(edge_id)
        return edge

    def get_node(self, node_id: str) -> Optional[KnowledgeNode]:
        return self._nodes.get(node_id)

    def get_nodes_by_type(self, node_type: str) -> list[KnowledgeNode]:
        node_ids = self._type_index.get(node_type, set())
        return [self._nodes[nid] for nid in node_ids if nid in self._nodes]

    def get_neighbors(self, node_id: str, depth: int = 1) -> dict:
        """Get all connected nodes up to specified depth."""
        visited = set()
        result_nodes = []
        result_edges = []

        def _traverse(nid: str, current_depth: int):
            if nid in visited or current_depth > depth:
                return
            visited.add(nid)

            if nid in self._nodes:
                result_nodes.append(self._nodes[nid].to_dict())

            for edge_id in self._adjacency.get(nid, []):
                edge = self._edges[edge_id]
                result_edges.append(edge.to_dict())
                next_id = edge.target_id if edge.source_id == nid else edge.source_id
                _traverse(next_id, current_depth + 1)

        _traverse(node_id, 0)
        return {"nodes": result_nodes, "edges": result_edges}

    def query_attack_chains(self, params: dict) -> dict:
        """Query for attack chains matching given criteria."""
        chains = self.get_nodes_by_type("attack_chain")
        results = []

        for chain in chains:
            match = True
            for key, value in params.items():
                if key in chain.properties and chain.properties[key] != value:
                    match = False
                    break
            if match:
                chain_data = chain.to_dict()
                chain_data["related"] = self.get_neighbors(chain.node_id, depth=2)
                results.append(chain_data)

        return {"chains": results, "total": len(results)}

    def query_entity_relations(self, entity_id: str, depth: int = 3) -> dict:
        """Get all relations for an entity."""
        return self.get_neighbors(entity_id, depth)

    def query_threat_context(self, params: dict) -> dict:
        """Query threat context — actors, TTPs, campaigns."""
        actors = self.get_nodes_by_type("threat_actor")
        iocs = self.get_nodes_by_type("ioc")

        matching_actors = [a.to_dict() for a in actors if any(
            params.get(k) == v for k, v in a.properties.items()
        )] if params else [a.to_dict() for a in actors]

        return {
            "threat_actors": matching_actors,
            "ioc_count": len(iocs),
            "metadata": {"query_params": params},
        }

    def query_asset_risk(self, params: dict) -> dict:
        """Query asset risk based on vulnerability and threat relationships."""
        assets = self.get_nodes_by_type("asset")
        vulns = self.get_nodes_by_type("vulnerability")

        risk_map = []
        for asset in assets:
            asset_data = asset.to_dict()
            connected = self.get_neighbors(asset.node_id, depth=2)
            vuln_count = sum(1 for n in connected["nodes"] if n["type"] == "vulnerability")
            asset_data["vulnerability_count"] = vuln_count
            asset_data["risk_score"] = min(vuln_count * 0.15, 1.0)
            risk_map.append(asset_data)

        risk_map.sort(key=lambda x: x["risk_score"], reverse=True)
        return {"assets": risk_map, "total": len(risk_map)}

    def build_bead_chain(self, incident_ids: list[str]) -> dict:
        """Build a Bead Memory chain linking related incidents."""
        chain_id = str(uuid.uuid4())
        chain_node = self.add_node(
            "attack_chain",
            f"Bead Chain {chain_id[:8]}",
            {
                "chain_id": chain_id,
                "stages": len(incident_ids),
                "kill_chain_phase": "multi_stage",
                "confidence": 0.75,
                "incident_ids": incident_ids,
            },
        )

        for inc_id in incident_ids:
            if inc_id in self._nodes:
                self.add_edge(
                    chain_node.node_id,
                    inc_id,
                    "contains_stage",
                    {"order": incident_ids.index(inc_id)},
                )

        return {
            "chain_id": chain_id,
            "node_id": chain_node.node_id,
            "stages": len(incident_ids),
            "created": True,
        }

    def seed_demo_data(self):
        """Seed the knowledge graph with demo security data."""
        # Assets
        assets = []
        for name, env, crit in [
            ("web-server-01", "production", "critical"),
            ("db-server-01", "production", "critical"),
            ("api-gateway-01", "production", "high"),
            ("dev-server-01", "development", "low"),
            ("s3-data-bucket", "production", "critical"),
            ("ec2-worker-01", "production", "medium"),
        ]:
            node = self.add_node("asset", name, {"hostname": name, "environment": env, "criticality": crit})
            assets.append(node)

        # Vulnerabilities
        vulns = []
        for cve, cvss, sev in [
            ("CVE-2024-21762", 9.8, "critical"),
            ("CVE-2024-3400", 10.0, "critical"),
            ("CVE-2024-1709", 8.4, "high"),
            ("CVE-2024-0204", 9.8, "critical"),
        ]:
            node = self.add_node("vulnerability", cve, {"cve_id": cve, "cvss": cvss, "severity": sev, "patch_available": True})
            vulns.append(node)

        # Threat actors
        actors = []
        for name, typ, motivation in [
            ("APT29", "nation_state", "espionage"),
            ("FIN7", "cybercrime", "financial"),
            ("Lazarus Group", "nation_state", "financial"),
        ]:
            node = self.add_node("threat_actor", name, {"name": name, "type": typ, "motivation": motivation})
            actors.append(node)

        # IOCs
        iocs = []
        for val, ioc_type in [
            ("185.220.101.0/24", "ip_range"),
            ("malware.dll", "filename"),
            ("a1b2c3d4e5f6", "hash"),
            ("evil-domain.com", "domain"),
        ]:
            node = self.add_node("ioc", val, {"value": val, "type": ioc_type, "confidence": 0.85})
            iocs.append(node)

        # Create relationships
        for i, vuln in enumerate(vulns):
            self.add_edge(assets[i % len(assets)].node_id, vuln.node_id, "has_vulnerability")

        for actor in actors:
            self.add_edge(actor.node_id, vulns[0].node_id, "exploits")
            self.add_edge(actor.node_id, iocs[0].node_id, "uses_indicator")

        for ioc in iocs:
            self.add_edge(ioc.node_id, actors[0].node_id, "attributed_to")

        logger.info("knowledge_graph.seeded", nodes=len(self._nodes), edges=len(self._edges))

    def get_stats(self) -> dict:
        """Get knowledge graph statistics."""
        return {
            "total_nodes": len(self._nodes),
            "total_edges": len(self._edges),
            "node_types": {k: len(v) for k, v in self._type_index.items()},
        }


# Singleton
_graph: Optional[SecurityKnowledgeGraph] = None


def get_knowledge_graph() -> SecurityKnowledgeGraph:
    global _graph
    if _graph is None:
        _graph = SecurityKnowledgeGraph()
        _graph.seed_demo_data()
    return _graph
