"""Unit tests for Phase 4 LLMOps: Prompt Registry, Model Router, Usage Ledger, Quality Gates."""

import pytest

from financial_rag.application.llmops.experiments import (
    ExperimentTracker,
    evaluate_quality_gates,
)
from financial_rag.application.llmops.model_router import (
    ModelRegistry,
    ModelRouter,
    ModelSpec,
    UsageLedger,
    UsageRecord,
)
from financial_rag.application.llmops.prompt_registry import PromptRegistry, PromptStatus


def test_prompt_registry_activation_and_rollback() -> None:
    reg = PromptRegistry()
    reg.register("qa", "1.0.0", "financial_qa", "v1 {q}", ("q",), PromptStatus.ACTIVE)
    reg.register("qa", "1.1.0", "financial_qa", "v2 {q}", ("q",), PromptStatus.DRAFT)

    with pytest.raises(ValueError, match="evaluated or approved"):
        reg.approve_and_activate("qa", "1.1.0")

    reg.register("qa", "1.2.0", "financial_qa", "v3 {q}", ("q",), PromptStatus.EVALUATED)
    act = reg.approve_and_activate("qa", "1.2.0")
    assert act.status == PromptStatus.ACTIVE

    rb = reg.rollback("qa", "1.0.0")
    assert rb.version == "1.0.0"
    assert reg.get_active("qa") is not None
    assert reg.get_active("qa").version == "1.0.0"  # type: ignore[union-attr]


def test_model_router_enforces_deterministic_and_external_transfer_policies() -> None:
    reg = ModelRegistry()
    reg.register(ModelSpec("mock", "mock-llm", ("text",), True, 8192, False, 0.0, 0.0, True))
    reg.register(ModelSpec("gemini", "gemini-3.5-flash-lite", ("text", "image"), True, 1048576, True, 0.0001, 0.0004, True))
    router = ModelRouter(reg)

    calc = router.select_model("calculation")
    assert calc.provider == "deterministic"

    # External transfer disabled -> stays on local/mock
    vis_blocked = router.select_model("vision_qa", required_modality="image", allow_external_transfer=False)
    assert vis_blocked.provider == "mock"

    # External transfer enabled -> selects gemini
    vis_allowed = router.select_model("vision_qa", required_modality="image", allow_external_transfer=True)
    assert vis_allowed.provider == "gemini"


def test_usage_ledger_experiment_compare_and_quality_gates() -> None:
    ledger = UsageLedger()
    ledger.record(UsageRecord("tenant-a", "s1", "gemini", "gemini-3.5-flash-lite", "vision", 1000, 200, 0.00018))
    ledger.record(UsageRecord("tenant-b", "s2", "mock", "mock-llm", "qa", 500, 100, 0.0))
    sum_a = ledger.summarize_tenant("tenant-a")
    assert sum_a["total_tokens"] == 1200

    tracker = ExperimentTracker()
    r1 = tracker.log_run("v1", "fixture", "m1", "1.0", {"recall_at_5": 0.92, "calc_acc": 1.0})
    r2 = tracker.log_run("v1", "fixture", "m2", "1.1", {"recall_at_5": 0.95, "calc_acc": 1.0})
    cmp = tracker.compare(r1.run_id, r2.run_id)
    assert cmp["metric_deltas"]["recall_at_5"] == 0.03

    gate_pass = evaluate_quality_gates({"recall_at_5": 0.92}, {"recall_at_5": 0.90})
    assert gate_pass["passed"] is True

    gate_fail = evaluate_quality_gates({"recall_at_5": 0.80}, {"recall_at_5": 0.90})
    assert gate_fail["passed"] is False
    assert gate_fail["failures"][0]["metric"] == "recall_at_5"
