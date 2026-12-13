"""Verified Deterministic Financial Calculation & Temporal Consistency Engine (Phase 2.8 & 2.10)."""

from decimal import ROUND_HALF_UP, Decimal

from financial_rag.common.types import ValueCertainty
from financial_rag.domain.entities.research import (
    PeriodSpecification,
    VerifiedCalculationResult,
)

_QUANT = Decimal("0.0001")


def _round(val: Decimal) -> Decimal:
    return val.quantize(_QUANT, rounding=ROUND_HALF_UP)


def validate_operand_certainty(certainties: list[ValueCertainty]) -> tuple[bool, str]:
    """Reject uncertain OCR or visually estimated chart values from deterministic math."""
    for cert in certainties:
        if cert != ValueCertainty.EXACT:
            return False, f"Operand certainty '{cert.value}' is not EXACT; cannot compute verified result."
    return True, ""


def validate_temporal_compatibility(periods: list[PeriodSpecification]) -> tuple[bool, str]:
    """Ensure periods being compared or combined are compatible."""
    if len(periods) < 2:
        return True, ""
    kinds = {p.kind for p in periods}
    if len(kinds) > 1:
        return False, f"Incompatible period types in comparison: {[k.value for k in kinds]}"
    return True, ""


def calculate_growth_rate(
    previous_value: Decimal,
    current_value: Decimal,
    unit: str,
    periods: tuple[str, str],
    evidence_ids: tuple[str, ...],
    certainties: list[ValueCertainty] | None = None,
) -> VerifiedCalculationResult:
    """Compute deterministic percentage growth rate with zero/negative-base guards."""
    if certainties:
        ok, reason = validate_operand_certainty(certainties)
        if not ok:
            return VerifiedCalculationResult(
                formula_id="growth_rate",
                formula_definition="(current - previous) / previous * 100",
                operands={"previous": previous_value, "current": current_value},
                evidence_ids=evidence_ids,
                unit=unit,
                periods=periods,
                result=None,
                validation_status="rejected",
                reason=reason,
            )

    if previous_value <= Decimal("0"):
        return VerifiedCalculationResult(
            formula_id="growth_rate",
            formula_definition="(current - previous) / previous * 100",
            operands={"previous": previous_value, "current": current_value},
            evidence_ids=evidence_ids,
            unit=unit,
            periods=periods,
            result=None,
            validation_status="rejected",
            reason="Growth rate undefined or misleading when starting value is zero or negative.",
        )

    pct = ((current_value - previous_value) / previous_value) * Decimal("100")
    return VerifiedCalculationResult(
        formula_id="growth_rate",
        formula_definition="(current - previous) / previous * 100",
        operands={"previous": previous_value, "current": current_value},
        evidence_ids=evidence_ids,
        unit="%",
        periods=periods,
        result=_round(pct),
        validation_status="verified",
    )


def calculate_margin(
    numerator: Decimal,
    revenue: Decimal,
    margin_name: str,
    period: str,
    evidence_ids: tuple[str, ...],
) -> VerifiedCalculationResult:
    """Compute deterministic profit/operating margin percentage."""
    if revenue <= Decimal("0"):
        return VerifiedCalculationResult(
            formula_id=margin_name,
            formula_definition=f"{margin_name} = numerator / revenue * 100",
            operands={"numerator": numerator, "revenue": revenue},
            evidence_ids=evidence_ids,
            unit="%",
            periods=(period,),
            result=None,
            validation_status="rejected",
            reason="Margin undefined when revenue is zero or negative.",
        )
    res = (numerator / revenue) * Decimal("100")
    return VerifiedCalculationResult(
        formula_id=margin_name,
        formula_definition=f"{margin_name} = numerator / revenue * 100",
        operands={"numerator": numerator, "revenue": revenue},
        evidence_ids=evidence_ids,
        unit="%",
        periods=(period,),
        result=_round(res),
        validation_status="verified",
    )


def calculate_cagr(
    start_value: Decimal,
    end_value: Decimal,
    years: int,
    periods: tuple[str, str],
    evidence_ids: tuple[str, ...],
) -> VerifiedCalculationResult:
    """Compute Compound Annual Growth Rate over a positive number of years."""
    if years <= 0 or start_value <= Decimal("0") or end_value <= Decimal("0"):
        return VerifiedCalculationResult(
            formula_id="cagr",
            formula_definition="((end / start) ** (1 / years) - 1) * 100",
            operands={"start": start_value, "end": end_value, "years": Decimal(years)},
            evidence_ids=evidence_ids,
            unit="%",
            periods=periods,
            result=None,
            validation_status="rejected",
            reason="CAGR requires positive start/end values and years > 0.",
        )
    ratio = float(end_value / start_value)
    cagr_pct = Decimal(str((ratio ** (1.0 / years) - 1.0) * 100.0))
    return VerifiedCalculationResult(
        formula_id="cagr",
        formula_definition="((end / start) ** (1 / years) - 1) * 100",
        operands={"start": start_value, "end": end_value, "years": Decimal(years)},
        evidence_ids=evidence_ids,
        unit="%",
        periods=periods,
        result=_round(cagr_pct),
        validation_status="verified",
    )
