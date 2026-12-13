"""Evidence Conflict Detection & Resolution (Phase 2.11)."""

from typing import Any
from uuid import uuid4

from financial_rag.domain.entities.research import EvidenceConflict


def detect_evidence_conflicts(facts: list[dict[str, Any]]) -> list[EvidenceConflict]:
    """Detect conflicting values, currencies, or scales for the same metric & period."""
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for fact in facts:
        metric = str(fact.get("metric", "")).lower().strip()
        period = str(fact.get("period", "")).lower().strip()
        if not metric or not period:
            continue
        grouped.setdefault((metric, period), []).append(fact)

    conflicts: list[EvidenceConflict] = []
    for (metric, period), items in grouped.items():
        if len(items) < 2:
            continue
        currencies = {str(i.get("currency", "USD")) for i in items}
        scales = {str(i.get("scale", "1")) for i in items}
        values = {str(i.get("value", "")) for i in items if i.get("value") is not None}

        if len(currencies) > 1:
            conflicts.append(
                EvidenceConflict(
                    conflict_id=str(uuid4()),
                    category="currency_mismatch",
                    metric=metric,
                    period=period,
                    values=tuple(sorted(values)),
                    source_ids=tuple(str(i.get("source_id", "")) for i in items),
                    resolution_rationale="Different currencies detected; explicit FX rate required.",
                    resolved=False,
                )
            )
        elif len(scales) > 1:
            conflicts.append(
                EvidenceConflict(
                    conflict_id=str(uuid4()),
                    category="scale_mismatch",
                    metric=metric,
                    period=period,
                    values=tuple(sorted(values)),
                    source_ids=tuple(str(i.get("source_id", "")) for i in items),
                    resolution_rationale="Different financial scales detected (e.g. millions vs thousands).",
                    resolved=False,
                )
            )
        elif len(values) > 1:
            conflicts.append(
                EvidenceConflict(
                    conflict_id=str(uuid4()),
                    category="value_disagreement",
                    metric=metric,
                    period=period,
                    values=tuple(sorted(values)),
                    source_ids=tuple(str(i.get("source_id", "")) for i in items),
                    resolution_rationale="Multiple distinct values reported for same metric and period.",
                    resolved=False,
                )
            )
    return conflicts
