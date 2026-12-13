"""FastAPI endpoints for Phase 2 Agentic Financial Research (tenant-isolated)."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from financial_rag.api.dependencies import require_permission
from financial_rag.application.research.orchestrator import ResearchOrchestrator
from financial_rag.domain.entities.research import ExecutionBudget
from financial_rag.domain.entities.security import Permission, PrincipalContext

router = APIRouter(prefix="/research", tags=["Agentic Research"])

_orchestrator = ResearchOrchestrator()


class CreateResearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    max_steps: int = Field(default=12, ge=1, le=20)
    max_retrieval_rounds: int = Field(default=4, ge=1, le=10)


@router.post("/sessions", status_code=status.HTTP_201_CREATED, summary="Create and run a bounded research session")
async def create_research_session(
    body: CreateResearchRequest,
    principal: PrincipalContext = Depends(require_permission(Permission.ANSWERS_EXECUTE)),
) -> dict[str, Any]:
    session = _orchestrator.create_session(
        tenant_id=principal.tenant_id,
        user_id=principal.user_id,
        raw_query=body.query,
        budget=ExecutionBudget(
            max_steps=body.max_steps,
            max_retrieval_rounds=body.max_retrieval_rounds,
        ),
    )
    await _orchestrator.execute_session(session.session_id, tenant_id=principal.tenant_id)
    return {
        "session_id": session.session_id,
        "tenant_id": session.tenant_id,
        "status": session.status.value,
        "plan_id": session.plan.plan_id if session.plan else None,
        "steps": [
            {"step_id": s.step_id, "step_type": s.step_type, "status": s.status}
            for s in (session.plan.steps if session.plan else [])
        ],
        "final_report": session.final_report,
    }


@router.get("/sessions/{session_id}", summary="Retrieve tenant-scoped research session")
async def get_research_session(
    session_id: str,
    principal: PrincipalContext = Depends(require_permission(Permission.ANSWERS_EXECUTE)),
) -> dict[str, Any]:
    session = _orchestrator.get_session(session_id, tenant_id=principal.tenant_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Research session not found.")
    return {
        "session_id": session.session_id,
        "tenant_id": session.tenant_id,
        "status": session.status.value,
        "audit_trail": session.audit_trail,
        "final_report": session.final_report,
    }


@router.post("/sessions/{session_id}/cancel", summary="Cancel a tenant-scoped research session")
async def cancel_research_session(
    session_id: str,
    principal: PrincipalContext = Depends(require_permission(Permission.ANSWERS_EXECUTE)),
) -> dict[str, Any]:
    session = _orchestrator.cancel_session(session_id, tenant_id=principal.tenant_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Research session not found.")
    return {"session_id": session.session_id, "status": session.status.value}


@router.get("/sessions/{session_id}/graph", summary="Retrieve tenant-scoped Truth Graph supporting evidence")
async def get_research_truth_graph(
    session_id: str,
    principal: PrincipalContext = Depends(require_permission(Permission.ANSWERS_EXECUTE)),
) -> dict[str, Any]:
    session = _orchestrator.get_session(session_id, tenant_id=principal.tenant_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Research session not found.")
    nodes = _orchestrator.truth_graph.get_supporting_evidence(session_id, tenant_id=principal.tenant_id)
    return {
        "session_id": session_id,
        "supporting_nodes": [{"node_id": n.node_id, "node_type": n.node_type, "label": n.label} for n in nodes],
    }
