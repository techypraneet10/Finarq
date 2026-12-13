"""Bounded Research Planning Engine with DAG validation (Phase 2.2)."""

from uuid import uuid4

from financial_rag.domain.entities.research import ResearchPlan, ResearchQuery, ResearchStep
from financial_rag.domain.exceptions import ValidationError

ALLOWED_TOOLS: frozenset[str] = frozenset(
    {
        "search_documents",
        "retrieve_financial_evidence",
        "retrieve_table_cells",
        "retrieve_chart_regions",
        "calculate_financial_metric",
        "detect_evidence_conflict",
        "verify_citation",
    }
)


def validate_research_plan(plan: ResearchPlan) -> None:
    """Validate plan size, tool allowlist, missing dependencies, and acyclicity."""
    if not plan.steps or len(plan.steps) > plan.max_steps:
        raise ValidationError(
            message=f"Research plan step count ({len(plan.steps)}) must be between 1 and {plan.max_steps}."
        )

    step_ids = {s.step_id for s in plan.steps}
    adj: dict[str, tuple[str, ...]] = {}
    for step in plan.steps:
        if step.required_tool and step.required_tool not in ALLOWED_TOOLS:
            raise ValidationError(
                message=f"Unsupported or unauthorized tool '{step.required_tool}' in plan."
            )
        for dep in step.dependencies:
            if dep not in step_ids:
                raise ValidationError(
                    message=f"Step '{step.step_id}' depends on unknown step '{dep}'."
                )
        adj[step.step_id] = step.dependencies

    # Cycle detection (DFS)
    visiting: set[str] = set()
    visited: set[str] = set()

    def _dfs(node: str) -> None:
        if node in visiting:
            raise ValidationError(message=f"Cyclic dependency detected at step '{node}'.")
        if node in visited:
            return
        visiting.add(node)
        for dep in adj.get(node, ()):
            _dfs(dep)
        visiting.remove(node)
        visited.add(node)

    for sid in step_ids:
        _dfs(sid)


def build_research_plan(compiled: ResearchQuery, max_steps: int = 12) -> ResearchPlan:
    """Construct a deterministic, bounded execution plan for a compiled ResearchQuery."""
    steps: list[ResearchStep] = [
        ResearchStep(
            step_id="step_retrieve",
            step_type="retrieval",
            description="Retrieve tenant-scoped financial evidence.",
            required_tool="retrieve_financial_evidence",
        )
    ]

    last_id = "step_retrieve"
    if compiled.is_cross_modal:
        steps.append(
            ResearchStep(
                step_id="step_multimodal",
                step_type="multimodal_analysis",
                description="Inspect supporting chart and table regions.",
                dependencies=(last_id,),
                required_tool="retrieve_chart_regions",
            )
        )
        last_id = "step_multimodal"

    if compiled.calculations:
        steps.append(
            ResearchStep(
                step_id="step_calculate",
                step_type="calculation",
                description="Execute deterministic financial calculations on verified operands.",
                dependencies=(last_id,),
                required_tool="calculate_financial_metric",
            )
        )
        last_id = "step_calculate"

    steps.append(
        ResearchStep(
            step_id="step_conflict",
            step_type="conflict_check",
            description="Check for conflicting values, periods, or currencies.",
            dependencies=(last_id,),
            required_tool="detect_evidence_conflict",
        )
    )
    steps.append(
        ResearchStep(
            step_id="step_verify",
            step_type="verification",
            description="Verify citations and synthesize evidence-grounded report.",
            dependencies=("step_conflict",),
            required_tool="verify_citation",
        )
    )

    plan = ResearchPlan(plan_id=f"plan-{uuid4()}", steps=steps, max_steps=max_steps)
    validate_research_plan(plan)
    return plan
