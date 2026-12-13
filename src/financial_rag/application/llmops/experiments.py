"""Experiment Tracking, Quality Regression Gates & User Feedback Store (Phase 4.11, 4.20, 4.21)."""

from dataclasses import dataclass
from typing import Any
from uuid import uuid4


@dataclass
class ExperimentRun:
    run_id: str
    dataset_version: str
    execution_mode: str
    model_id: str
    prompt_version: str
    metrics: dict[str, float]
    notes: str = ""


class ExperimentTracker:
    def __init__(self) -> None:
        self._runs: dict[str, ExperimentRun] = {}

    def log_run(
        self,
        dataset_version: str,
        execution_mode: str,
        model_id: str,
        prompt_version: str,
        metrics: dict[str, float],
        notes: str = "",
    ) -> ExperimentRun:
        run_id = f"exp-{uuid4()}"
        run = ExperimentRun(
            run_id=run_id,
            dataset_version=dataset_version,
            execution_mode=execution_mode,
            model_id=model_id,
            prompt_version=prompt_version,
            metrics=metrics,
            notes=notes,
        )
        self._runs[run_id] = run
        return run

    def compare(self, run_a_id: str, run_b_id: str) -> dict[str, Any]:
        a = self._runs[run_a_id]
        b = self._runs[run_b_id]
        diffs = {
            k: round(b.metrics.get(k, 0.0) - a.metrics.get(k, 0.0), 4)
            for k in set(a.metrics) | set(b.metrics)
        }
        return {"run_a": run_a_id, "run_b": run_b_id, "metric_deltas": diffs}


def evaluate_quality_gates(
    metrics: dict[str, float],
    thresholds: dict[str, float],
) -> dict[str, Any]:
    """Check evaluation metrics against mandatory quality regression gates."""
    failures: list[dict[str, float | str]] = []
    for key, min_val in thresholds.items():
        observed = metrics.get(key, 0.0)
        if observed < min_val:
            failures.append({"metric": key, "observed": observed, "required_min": min_val})
    return {"passed": len(failures) == 0, "failures": failures}


@dataclass(frozen=True)
class FeedbackItem:
    feedback_id: str
    tenant_id: str
    session_id: str
    category: str
    comment: str
    review_status: str = "pending_review"


class FeedbackStore:
    def __init__(self) -> None:
        self._items: list[FeedbackItem] = []

    def submit(self, tenant_id: str, session_id: str, category: str, comment: str) -> FeedbackItem:
        item = FeedbackItem(
            feedback_id=f"fb-{uuid4()}",
            tenant_id=tenant_id,
            session_id=session_id,
            category=category,
            comment=comment,
        )
        self._items.append(item)
        return item

    def list_for_tenant(self, tenant_id: str) -> list[FeedbackItem]:
        return [i for i in self._items if i.tenant_id == tenant_id]
