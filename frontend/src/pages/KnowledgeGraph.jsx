import React, { useState, useEffect, useRef, useCallback } from "react";
import { GitBranch, Search, ZoomIn, ZoomOut, RotateCcw, Database } from "lucide-react";
import { StatusBadge } from "../components/MetricCard";

// Node type configs
const NODE_TYPES = {
  asset: { color: "#3b82f6", label: "Assets" },
  vulnerability: { color: "#ef4444", label: "Vulnerabilities" },
  threat_actor: { color: "#f97316", label: "Threat Actors" },
  ioc: { color: "#a855f7", label: "IOCs" },
  attack_chain: { color: "#eab308", label: "Attack Chains" },
  incident: { color: "#06b6d4", label: "Incidents" },
};

// Generate demo graph data
const generateGraph = () => {
  const nodes = [];
  const edges = [];
  let id = 0;

  // Assets
  const assets = ["web-server-01", "db-server-01", "api-gateway", "s3-bucket", "ec2-worker"].map((name) => {
    const node = { id: id++, label: name, type: "asset", x: 0, y: 0 };
    nodes.push(node);
    return node;
  });

  // Vulnerabilities
  const vulns = ["CVE-2024-21762", "CVE-2024-3400", "CVE-2024-1709", "CVE-2024-0204"].map((name) => {
    const node = { id: id++, label: name, type: "vulnerability", x: 0, y: 0 };
    nodes.push(node);
    return node;
  });

  // Threat actors
  const actors = ["APT29", "FIN7", "Lazarus"].map((name) => {
    const node = { id: id++, label: name, type: "threat_actor", x: 0, y: 0 };
    nodes.push(node);
    return node;
  });

  // IOCs
  const iocs = ["185.220.101.x", "malware.dll", "evil-domain.com", "a1b2c3d4"].map((name) => {
    const node = { id: id++, label: name, type: "ioc", x: 0, y: 0 };
    nodes.push(node);
    return node;
  });

  // Attack chains
  const chains = ["Bead Chain α", "Bead Chain β"].map((name) => {
    const node = { id: id++, label: name, type: "attack_chain", x: 0, y: 0 };
    nodes.push(node);
    return node;
  });

  // Edges
  assets.forEach((a, i) => {
    if (vulns[i]) edges.push({ source: a.id, target: vulns[i].id, label: "has_vulnerability" });
  });
  actors.forEach((a) => {
    edges.push({ source: a.id, target: vulns[0].id, label: "exploits" });
    edges.push({ source: a.id, target: iocs[0].id, label: "uses_indicator" });
  });
  iocs.forEach((i) => edges.push({ source: i.id, target: actors[0].id, label: "attributed_to" }));
  chains.forEach((c, i) => {
    edges.push({ source: c.id, target: assets[i].id, label: "contains_stage" });
    edges.push({ source: c.id, target: vulns[i].id, label: "contains_stage" });
  });

  // Layout: simple force-directed positions
  const cx = 400, cy = 300, r = 220;
  nodes.forEach((n, i) => {
    const angle = (2 * Math.PI * i) / nodes.length;
    const typeOffset = Object.keys(NODE_TYPES).indexOf(n.type) * 30;
    n.x = cx + (r + typeOffset * 0.5) * Math.cos(angle) + (Math.random() - 0.5) * 40;
    n.y = cy + (r + typeOffset * 0.5) * Math.sin(angle) + (Math.random() - 0.5) * 40;
  });

  return { nodes, edges };
};

export default function KnowledgeGraph() {
  const [graph] = useState(generateGraph);
  const [selectedNode, setSelectedNode] = useState(null);
  const [hoveredNode, setHoveredNode] = useState(null);
  const [zoom, setZoom] = useState(1);
  const [filter, setFilter] = useState("all");
  const canvasRef = useRef(null);

  const filteredNodes = filter === "all" ? graph.nodes : graph.nodes.filter((n) => n.type === filter);
  const filteredIds = new Set(filteredNodes.map((n) => n.id));
  const filteredEdges = graph.edges.filter((e) => filteredIds.has(e.source) && filteredIds.has(e.target));

  const getConnected = (nodeId) => {
    const connected = new Set();
    graph.edges.forEach((e) => {
      if (e.source === nodeId) connected.add(e.target);
      if (e.target === nodeId) connected.add(e.source);
    });
    return connected;
  };

  const selectedConnected = selectedNode !== null ? getConnected(selectedNode) : new Set();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Knowledge Graph</h1>
        <p className="text-sm text-slate-500 mt-1">Security context, attack chains, and Bead Memory correlations</p>
      </div>

      {/* Controls */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <select
            value={filter}
            onChange={(e) => { setFilter(e.target.value); setSelectedNode(null); }}
            className="bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-300 focus:outline-none"
          >
            <option value="all">All Entities</option>
            {Object.entries(NODE_TYPES).map(([key, cfg]) => (
              <option key={key} value={key}>{cfg.label}</option>
            ))}
          </select>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={() => setZoom((z) => Math.min(z + 0.2, 2))} className="btn-secondary p-2"><ZoomIn size={16} /></button>
          <button onClick={() => setZoom((z) => Math.max(z - 0.2, 0.4))} className="btn-secondary p-2"><ZoomOut size={16} /></button>
          <button onClick={() => { setZoom(1); setSelectedNode(null); }} className="btn-secondary p-2"><RotateCcw size={16} /></button>
          <span className="text-xs text-slate-500 ml-2">{graph.nodes.length} nodes · {graph.edges.length} edges</span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
        {/* Graph Canvas */}
        <div className="lg:col-span-3 card overflow-hidden" style={{ minHeight: 500 }}>
          <svg
            width="100%"
            height="500"
            viewBox={`0 0 ${800 / zoom} ${600 / zoom}`}
            className="cursor-grab"
          >
            <defs>
              <marker id="arrow" markerWidth="6" markerHeight="6" refX="20" refY="3" orient="auto">
                <path d="M0,0 L0,6 L6,3 z" fill="#334155" />
              </marker>
            </defs>

            {/* Edges */}
            {filteredEdges.map((e, i) => {
              const src = graph.nodes.find((n) => n.id === e.source);
              const tgt = graph.nodes.find((n) => n.id === e.target);
              if (!src || !tgt) return null;
              const isHighlighted = selectedNode !== null && (e.source === selectedNode || e.target === selectedNode);
              return (
                <line
                  key={i}
                  x1={src.x}
                  y1={src.y}
                  x2={tgt.x}
                  y2={tgt.y}
                  stroke={isHighlighted ? "#2ba3ff" : "#1e293b"}
                  strokeWidth={isHighlighted ? 2 : 1}
                  markerEnd="url(#arrow)"
                  opacity={selectedNode !== null && !isHighlighted ? 0.15 : 0.6}
                />
              );
            })}

            {/* Nodes */}
            {filteredNodes.map((node) => {
              const cfg = NODE_TYPES[node.type];
              const isSelected = node.id === selectedNode;
              const isConnected = selectedConnected.has(node.id);
              const dimmed = selectedNode !== null && !isSelected && !isConnected;
              return (
                <g
                  key={node.id}
                  onClick={() => setSelectedNode(isSelected ? null : node.id)}
                  onMouseEnter={() => setHoveredNode(node.id)}
                  onMouseLeave={() => setHoveredNode(null)}
                  style={{ cursor: "pointer" }}
                  opacity={dimmed ? 0.2 : 1}
                >
                  {isSelected && (
                    <circle cx={node.x} cy={node.y} r={18} fill="none" stroke={cfg.color} strokeWidth={2} opacity={0.4} />
                  )}
                  <circle
                    cx={node.x}
                    cy={node.y}
                    r={12}
                    fill={cfg.color}
                    opacity={0.8}
                    stroke={isSelected ? "#fff" : "transparent"}
                    strokeWidth={2}
                  />
                  <text
                    x={node.x}
                    y={node.y + 22}
                    textAnchor="middle"
                    fill="#94a3b8"
                    fontSize={9}
                    fontWeight={isSelected ? "bold" : "normal"}
                  >
                    {node.label}
                  </text>
                  {hoveredNode === node.id && (
                    <text x={node.x} y={node.y - 18} textAnchor="middle" fill="#e2e8f0" fontSize={10} fontWeight="bold">
                      {node.label}
                    </text>
                  )}
                </g>
              );
            })}
          </svg>

          {/* Legend */}
          <div className="flex items-center gap-4 mt-3 pt-3 border-t border-slate-800">
            {Object.entries(NODE_TYPES).map(([key, cfg]) => (
              <div key={key} className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded-full" style={{ backgroundColor: cfg.color }} />
                <span className="text-[10px] text-slate-500">{cfg.label}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Detail Panel */}
        <div className="card">
          {selectedNode !== null ? (() => {
            const node = graph.nodes.find((n) => n.id === selectedNode);
            const connected = getConnected(selectedNode);
            const connectedNodes = graph.nodes.filter((n) => connected.has(n.id));
            const nodeEdges = graph.edges.filter((e) => e.source === selectedNode || e.target === selectedNode);
            return (
              <div className="space-y-4">
                <div>
                  <div className="flex items-center gap-2 mb-2">
                    <span className="w-3 h-3 rounded-full" style={{ backgroundColor: NODE_TYPES[node.type]?.color }} />
                    <span className="text-xs text-slate-500 uppercase">{node.type}</span>
                  </div>
                  <h3 className="text-lg font-bold text-white">{node.label}</h3>
                </div>

                <div className="pt-3 border-t border-slate-800">
                  <p className="text-xs text-slate-500 uppercase tracking-wider mb-2">
                    Connections ({connectedNodes.length})
                  </p>
                  <div className="space-y-1.5 max-h-48 overflow-y-auto">
                    {connectedNodes.map((cn) => (
                      <div
                        key={cn.id}
                        onClick={() => setSelectedNode(cn.id)}
                        className="flex items-center gap-2 p-2 rounded-lg bg-slate-800/40 hover:bg-slate-800/80 cursor-pointer"
                      >
                        <span className="w-2 h-2 rounded-full" style={{ backgroundColor: NODE_TYPES[cn.type]?.color }} />
                        <span className="text-xs text-slate-300">{cn.label}</span>
                        <span className="text-[10px] text-slate-600 ml-auto">{cn.type}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-800">
                  <p className="text-xs text-slate-500 uppercase tracking-wider mb-2">Relationships</p>
                  <div className="space-y-1.5">
                    {nodeEdges.map((e, i) => {
                      const other = graph.nodes.find((n) => n.id === (e.source === selectedNode ? e.target : e.source));
                      return (
                        <div key={i} className="text-xs text-slate-400">
                          <span className="text-slate-500">→</span> {e.label} <span className="text-slate-300">{other?.label}</span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            );
          })() : (
            <div className="flex flex-col items-center justify-center py-12">
              <GitBranch size={40} className="text-slate-700 mb-3" />
              <p className="text-sm text-slate-500">Click a node to explore</p>
              <p className="text-xs text-slate-600 mt-1">Bead Memory chains link related incidents</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
