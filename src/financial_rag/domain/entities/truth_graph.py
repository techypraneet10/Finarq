"""Tenant-isolated Financial Truth Graph provenance model (Phase 2.9)."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class TruthGraphNode:
    node_id: str
    node_type: str  # Document, Page, Region, TableCell, FinancialEntity, FinancialPeriod, FinancialFact, Calculation, Claim, Citation, ResearchSession
    tenant_id: str
    label: str
    document_id: str | None = None
    version_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class TruthGraphEdge:
    edge_id: str
    source_id: str
    target_id: str
    edge_type: str  # CONTAINS, EXTRACTED_FROM, VALID_FOR_PERIOD, SUPPORTS, CONTRADICTS, CALCULATED_USING, VERIFIED_BY, CITES
    tenant_id: str


class FinancialTruthGraph:
    """In-memory tenant-isolated provenance graph with strict tenant boundary checks."""

    def __init__(self) -> None:
        self._nodes: dict[str, TruthGraphNode] = {}
        self._edges: list[TruthGraphEdge] = []

    def add_node(self, node: TruthGraphNode) -> None:
        self._nodes[node.node_id] = node

    def add_edge(self, edge: TruthGraphEdge) -> None:
        src = self._nodes.get(edge.source_id)
        tgt = self._nodes.get(edge.target_id)
        if not src or not tgt:
            raise ValueError("Both source and target nodes must exist before adding edge")
        if src.tenant_id != edge.tenant_id or tgt.tenant_id != edge.tenant_id:
            raise PermissionError("Cross-tenant Truth Graph edge is forbidden")
        self._edges.append(edge)

    def get_supporting_evidence(self, claim_or_calc_id: str, tenant_id: str) -> list[TruthGraphNode]:
        """Return all tenant-owned nodes supporting or used by the given node."""
        results: list[TruthGraphNode] = []
        for edge in self._edges:
            if edge.tenant_id != tenant_id:
                continue
            if edge.target_id == claim_or_calc_id and edge.edge_type in (
                "SUPPORTS",
                "CALCULATED_USING",
                "CITES",
                "EXTRACTED_FROM",
            ):
                node = self._nodes.get(edge.source_id)
                if node and node.tenant_id == tenant_id:
                    results.append(node)
        return results

    def get_conflicts(self, tenant_id: str) -> list[TruthGraphEdge]:
        return [
            e for e in self._edges if e.tenant_id == tenant_id and e.edge_type == "CONTRADICTS"
        ]

    def invalidate_document_version(self, document_id: str, version_id: str, tenant_id: str) -> int:
        """Remove nodes and edges belonging to a superseded document version."""
        removed_ids = {
            nid
            for nid, n in self._nodes.items()
            if n.tenant_id == tenant_id
            and n.document_id == document_id
            and n.version_id == version_id
        }
        for nid in removed_ids:
            del self._nodes[nid]
        self._edges = [
            e
            for e in self._edges
            if e.source_id not in removed_ids and e.target_id not in removed_ids
        ]
        return len(removed_ids)
