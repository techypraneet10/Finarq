"""Corrective RAG & Evidence Sufficiency Evaluator (Phase 2.6)."""

from typing import Any

from financial_rag.domain.entities.research import (
    EvidenceConflict,
    ResearchQuery,
    SufficiencyDecision,
)


def evaluate_evidence_sufficiency(
    compiled: ResearchQuery,
    evidence_items: list[dict[str, Any]],
    conflicts: list[EvidenceConflict],
) -> tuple[SufficiencyDecision, str]:
    """Determine if retrieved evidence is sufficient, partial, conflicting, or insufficient."""
    if conflicts and any(not c.resolved for c in conflicts):
        return (
            SufficiencyDecision.CONFLICTING,
            f"Detected {len(conflicts)} unresolved evidence conflict(s).",
        )
    if not evidence_items:
        return (
            SufficiencyDecision.INSUFFICIENT,
            "No tenant-scoped evidence items retrieved for the research query.",
        )

    if compiled.is_comparison and len(evidence_items) < 2:
        return (
            SufficiencyDecision.PARTIALLY_SUFFICIENT,
            "Comparison query requires at least two supporting evidence items.",
        )

    return SufficiencyDecision.SUFFICIENT, "Required evidence items and provenance present."
