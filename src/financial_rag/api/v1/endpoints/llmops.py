"""FastAPI LLMOps, Evaluation & Observability Management API (Phase 4.22)."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from financial_rag.api.dependencies import require_permission
from financial_rag.application.llmops.experiments import (
    ExperimentTracker,
    FeedbackStore,
    evaluate_quality_gates,
)
from financial_rag.application.llmops.model_router import (
    ModelRegistry,
    ModelRouter,
    ModelSpec,
    UsageLedger,
)
from financial_rag.application.llmops.prompt_registry import (
    PromptRegistry,
    PromptStatus,
)
from financial_rag.domain.entities.security import Permission, PrincipalContext

router = APIRouter(prefix="/llmops", tags=["LLMOps & Evaluation"])

_prompt_registry = PromptRegistry()
_prompt_registry.register(
    prompt_id="financial_qa_grounded",
    version="1.0.0",
    category="financial_qa",
    template="Answer using only verified evidence: {query}",
    required_variables=("query",),
    status=PromptStatus.ACTIVE,
)
_prompt_registry.register(
    prompt_id="financial_qa_grounded",
    version="1.1.0",
    category="financial_qa",
    template="Answer concisely with citations using verified evidence: {query}",
    required_variables=("query",),
    status=PromptStatus.EVALUATED,
)

_model_registry = ModelRegistry()
_model_registry.register(
    ModelSpec("mock", "mock-financial-llm", ("text",), True, 32768, False, 0.0, 0.0, True)
)
_model_registry.register(
    ModelSpec("gemini", "gemini-3.5-flash-lite", ("text", "image"), True, 1048576, True, 0.0001, 0.0004, True)
)
_router = ModelRouter(_model_registry)
_usage_ledger = UsageLedger()
_experiments = ExperimentTracker()
_feedback = FeedbackStore()


class FeedbackRequest(BaseModel):
    session_id: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1)
    comment: str = Field(..., min_length=1, max_length=2000)


class QualityGateRequest(BaseModel):
    metrics: dict[str, float]
    thresholds: dict[str, float]


@router.get("/models", summary="List registered models and capabilities")
async def list_models(
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
) -> dict[str, Any]:
    return {
        "models": [
            {
                "provider": m.provider,
                "model_id": m.model_id,
                "modalities": list(m.modalities),
                "is_external": m.is_external,
                "healthy": m.healthy,
            }
            for m in _model_registry.list_models()
        ]
    }


@router.get("/prompts", summary="List registered prompt versions")
async def list_prompts(
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
) -> dict[str, Any]:
    return {"prompts": _prompt_registry.list_prompts()}


@router.post("/prompts/{prompt_id}/activate/{version}", summary="Activate an evaluated prompt version")
async def activate_prompt(
    prompt_id: str,
    version: str,
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_WRITE)),
) -> dict[str, Any]:
    try:
        pv = _prompt_registry.approve_and_activate(prompt_id, version)
        return {"prompt_id": pv.prompt_id, "version": pv.version, "status": pv.status.value}
    except ValueError as ex:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ex)) from ex


@router.post("/prompts/{prompt_id}/rollback/{version}", summary="Roll back prompt to an approved version")
async def rollback_prompt(
    prompt_id: str,
    version: str,
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_WRITE)),
) -> dict[str, Any]:
    try:
        pv = _prompt_registry.rollback(prompt_id, version)
        return {"prompt_id": pv.prompt_id, "version": pv.version, "status": pv.status.value}
    except ValueError as ex:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ex)) from ex


@router.get("/usage", summary="Retrieve tenant-scoped token and estimated cost summary")
async def get_usage_summary(
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
) -> dict[str, Any]:
    return _usage_ledger.summarize_tenant(principal.tenant_id)


@router.post("/quality-gates", summary="Evaluate metrics against regression quality gates")
async def check_quality_gates(
    body: QualityGateRequest,
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
) -> dict[str, Any]:
    return evaluate_quality_gates(body.metrics, body.thresholds)


@router.post("/feedback", status_code=status.HTTP_201_CREATED, summary="Submit structured answer feedback")
async def submit_feedback(
    body: FeedbackRequest,
    principal: PrincipalContext = Depends(require_permission(Permission.ANSWERS_EXECUTE)),
) -> dict[str, Any]:
    item = _feedback.submit(principal.tenant_id, body.session_id, body.category, body.comment)
    return {"feedback_id": item.feedback_id, "review_status": item.review_status}


@router.get("/feedback", summary="List tenant-scoped answer feedback")
async def list_feedback(
    principal: PrincipalContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
) -> dict[str, Any]:
    items = _feedback.list_for_tenant(principal.tenant_id)
    return {
        "tenant_id": principal.tenant_id,
        "feedback": [
            {
                "feedback_id": i.feedback_id,
                "session_id": i.session_id,
                "category": i.category,
                "review_status": i.review_status,
            }
            for i in items
        ],
    }
