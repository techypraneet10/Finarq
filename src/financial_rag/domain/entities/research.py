"""Typed domain models for Phase 2 Agentic Financial Research."""

from dataclasses import dataclass, field
from decimal import Decimal
from enum import StrEnum
from typing import Any


class ResearchStatus(StrEnum):
    """Terminal and non-terminal states of a durable research session."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    PARTIALLY_COMPLETED = "partially_completed"
    NEEDS_CLARIFICATION = "needs_clarification"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    CANCELLED = "cancelled"
    BUDGET_EXHAUSTED = "budget_exhausted"
    FAILED = "failed"


class SufficiencyDecision(StrEnum):
    """Evidence sufficiency evaluation outcomes."""

    SUFFICIENT = "sufficient"
    PARTIALLY_SUFFICIENT = "partially_sufficient"
    INSUFFICIENT = "insufficient"
    CONFLICTING = "conflicting"
    INVALID = "invalid"


class PeriodKind(StrEnum):
    """Financial period classification for temporal consistency."""

    FISCAL_YEAR = "fiscal_year"
    CALENDAR_YEAR = "calendar_year"
    FISCAL_QUARTER = "fiscal_quarter"
    CALENDAR_QUARTER = "calendar_quarter"
    YTD = "ytd"
    TTM = "ttm"
    POINT_IN_TIME = "point_in_time"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class FinancialEntity:
    name: str
    ticker: str | None = None


@dataclass(frozen=True)
class PeriodSpecification:
    label: str
    kind: PeriodKind
    year: int | None = None
    quarter: int | None = None


@dataclass(frozen=True)
class MetricSpecification:
    name: str
    normalized_key: str
    is_flow: bool = True  # flow (revenue/income) vs stock (cash/assets/debt)


@dataclass(frozen=True)
class CalculationRequirement:
    operation: str  # revenue_growth, pct_change, margin, ratio, cagr, compare
    metrics: tuple[str, ...]
    periods: tuple[str, ...]


@dataclass(frozen=True)
class ResearchQuery:
    raw_query: str
    objective: str
    entities: tuple[FinancialEntity, ...]
    metrics: tuple[MetricSpecification, ...]
    periods: tuple[PeriodSpecification, ...]
    calculations: tuple[CalculationRequirement, ...]
    is_comparison: bool = False
    is_cross_modal: bool = False
    ambiguities: tuple[str, ...] = ()
    complexity: str = "simple"  # simple | multi_hop | comparison


@dataclass
class ResearchStep:
    step_id: str
    step_type: str
    description: str
    dependencies: tuple[str, ...] = ()
    required_tool: str | None = None
    status: str = "pending"
    output: dict[str, Any] = field(default_factory=dict)


@dataclass
class ResearchPlan:
    plan_id: str
    steps: list[ResearchStep]
    max_steps: int = 12


@dataclass
class ExecutionBudget:
    max_steps: int = 12
    max_retrieval_rounds: int = 4
    max_corrective_rounds: int = 2
    max_llm_calls: int = 5
    max_vlm_calls: int = 3
    max_tokens: int = 16000
    max_duration_seconds: float = 60.0
    max_evidence_items: int = 30
    steps_used: int = 0
    retrieval_rounds_used: int = 0
    corrective_rounds_used: int = 0
    llm_calls_used: int = 0
    vlm_calls_used: int = 0
    tokens_used: int = 0

    def is_exhausted(self) -> bool:
        return (
            self.steps_used >= self.max_steps
            or self.retrieval_rounds_used >= self.max_retrieval_rounds
            or self.llm_calls_used >= self.max_llm_calls
            or self.vlm_calls_used >= self.max_vlm_calls
            or self.tokens_used >= self.max_tokens
        )


@dataclass(frozen=True)
class VerifiedCalculationResult:
    formula_id: str
    formula_definition: str
    operands: dict[str, Decimal]
    evidence_ids: tuple[str, ...]
    unit: str
    periods: tuple[str, ...]
    result: Decimal | None
    rounding_policy: str = "ROUND_HALF_UP_4DP"
    validation_status: str = "verified"
    reason: str = ""


@dataclass(frozen=True)
class EvidenceConflict:
    conflict_id: str
    category: str
    metric: str
    period: str
    values: tuple[str, ...]
    source_ids: tuple[str, ...]
    resolution_rationale: str
    resolved: bool = False


@dataclass
class ResearchSession:
    session_id: str
    tenant_id: str
    user_id: str
    raw_query: str
    status: ResearchStatus = ResearchStatus.PENDING
    compiled_query: ResearchQuery | None = None
    plan: ResearchPlan | None = None
    budget: ExecutionBudget = field(default_factory=ExecutionBudget)
    evidence_items: list[dict[str, Any]] = field(default_factory=list)
    calculations: list[VerifiedCalculationResult] = field(default_factory=list)
    conflicts: list[EvidenceConflict] = field(default_factory=list)
    audit_trail: list[dict[str, Any]] = field(default_factory=list)
    final_report: dict[str, Any] = field(default_factory=dict)
    error_message: str | None = None
    cancelled: bool = False
