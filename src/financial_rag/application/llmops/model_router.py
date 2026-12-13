"""Provider/Model Registry, Policy-Driven Model Router & Usage Ledger (Phase 4.13-4.16)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelSpec:
    provider: str
    model_id: str
    modalities: tuple[str, ...]
    supports_structured_output: bool
    context_window: int
    is_external: bool
    input_cost_per_1k: float = 0.0
    output_cost_per_1k: float = 0.0
    healthy: bool = True


@dataclass(frozen=True)
class RoutingDecision:
    provider: str
    model_id: str
    rationale: str


@dataclass
class UsageRecord:
    tenant_id: str
    session_id: str
    provider: str
    model_id: str
    task_type: str
    input_tokens: int
    output_tokens: int
    estimated_cost_usd: float
    usage_source: str = "provider_reported"  # provider_reported | locally_estimated


class ModelRegistry:
    def __init__(self) -> None:
        self._models: dict[str, ModelSpec] = {}

    def register(self, spec: ModelSpec) -> None:
        self._models[f"{spec.provider}:{spec.model_id}"] = spec

    def list_models(self) -> list[ModelSpec]:
        return list(self._models.values())


class ModelRouter:
    """Policy-driven router respecting modality, external-transfer policy, and deterministic preference."""

    def __init__(self, registry: ModelRegistry) -> None:
        self._registry = registry

    def select_model(
        self,
        task_type: str,
        required_modality: str = "text",
        allow_external_transfer: bool = False,
        prefer_deterministic: bool = True,
    ) -> RoutingDecision:
        if prefer_deterministic and task_type in ("calculation", "citation_check", "period_norm"):
            return RoutingDecision(
                provider="deterministic",
                model_id="finarq-decimal-engine",
                rationale="Deterministic financial task routed without LLM invocation.",
            )

        candidates = [
            m
            for m in self._registry.list_models()
            if m.healthy
            and required_modality in m.modalities
            and (allow_external_transfer or not m.is_external)
        ]
        if not candidates:
            return RoutingDecision(
                provider="mock",
                model_id="mock-financial-llm",
                rationale="No external-permitted healthy model matched; routed to local/mock fallback.",
            )
        selected = sorted(candidates, key=lambda m: m.input_cost_per_1k)[0]
        return RoutingDecision(
            provider=selected.provider,
            model_id=selected.model_id,
            rationale=f"Selected lowest-cost healthy {required_modality}-capable model.",
        )


class UsageLedger:
    """Tenant-scoped token and estimated cost accounting."""

    def __init__(self) -> None:
        self._records: list[UsageRecord] = []

    def record(self, rec: UsageRecord) -> None:
        self._records.append(rec)

    def summarize_tenant(self, tenant_id: str) -> dict[str, object]:
        items = [r for r in self._records if r.tenant_id == tenant_id]
        return {
            "tenant_id": tenant_id,
            "request_count": len(items),
            "input_tokens": sum(r.input_tokens for r in items),
            "output_tokens": sum(r.output_tokens for r in items),
            "total_tokens": sum(r.input_tokens + r.output_tokens for r in items),
            "estimated_cost_usd": round(sum(r.estimated_cost_usd for r in items), 6),
        }
