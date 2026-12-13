"""Bounded Agentic Financial Research Orchestrator & Durable Session Store (Phase 2.3-2.15)."""

from typing import Any
from uuid import uuid4

from financial_rag.application.research.conflict_detector import detect_evidence_conflicts
from financial_rag.application.research.planner import build_research_plan
from financial_rag.application.research.query_compiler import compile_research_query
from financial_rag.application.research.sufficiency import evaluate_evidence_sufficiency
from financial_rag.domain.entities.research import (
    ExecutionBudget,
    ResearchSession,
    ResearchStatus,
    SufficiencyDecision,
)
from financial_rag.domain.entities.truth_graph import (
    FinancialTruthGraph,
    TruthGraphEdge,
    TruthGraphNode,
)


class ResearchOrchestrator:
    """State-machine orchestrator with durable sessions, budgets, and Truth Graph lineage."""

    def __init__(self) -> None:
        self._sessions: dict[str, ResearchSession] = {}
        self._truth_graph = FinancialTruthGraph()

    @property
    def truth_graph(self) -> FinancialTruthGraph:
        return self._truth_graph

    def create_session(
        self,
        tenant_id: str,
        user_id: str,
        raw_query: str,
        budget: ExecutionBudget | None = None,
    ) -> ResearchSession:
        session_id = f"res-{uuid4()}"
        session = ResearchSession(
            session_id=session_id,
            tenant_id=tenant_id,
            user_id=user_id,
            raw_query=raw_query,
            status=ResearchStatus.PENDING,
            budget=budget or ExecutionBudget(),
        )
        self._sessions[session_id] = session
        self._truth_graph.add_node(
            TruthGraphNode(
                node_id=session_id,
                node_type="ResearchSession",
                tenant_id=tenant_id,
                label=raw_query[:80],
            )
        )
        return session

    def get_session(self, session_id: str, tenant_id: str) -> ResearchSession | None:
        session = self._sessions.get(session_id)
        if not session or session.tenant_id != tenant_id:
            return None
        return session

    def cancel_session(self, session_id: str, tenant_id: str) -> ResearchSession | None:
        session = self.get_session(session_id, tenant_id)
        if not session:
            return None
        session.cancelled = True
        session.status = ResearchStatus.CANCELLED
        session.audit_trail.append({"stage": "cancelled", "reason": "User requested cancellation"})
        return session

    async def execute_session(
        self,
        session_id: str,
        tenant_id: str,
        retriever_fn: Any = None,
    ) -> ResearchSession | None:
        """Execute bounded research plan with corrective RAG, conflict checks, and report synthesis."""
        session = self.get_session(session_id, tenant_id)
        if not session:
            return None
        if session.cancelled:
            session.status = ResearchStatus.CANCELLED
            return session

        session.status = ResearchStatus.RUNNING
        compiled = compile_research_query(session.raw_query)
        session.compiled_query = compiled

        if compiled.ambiguities:
            session.status = ResearchStatus.NEEDS_CLARIFICATION
            session.audit_trail.append(
                {"stage": "query_compilation", "status": "needs_clarification", "ambiguities": list(compiled.ambiguities)}
            )
            session.final_report = {
                "status": session.status.value,
                "objective": compiled.objective,
                "ambiguities": list(compiled.ambiguities),
                "evidence_count": 0,
            }
            return session

        plan = build_research_plan(compiled, max_steps=session.budget.max_steps)
        session.plan = plan
        session.audit_trail.append(
            {"stage": "planning", "plan_id": plan.plan_id, "step_count": len(plan.steps)}
        )

        # Bounded retrieval + corrective loop
        for step in plan.steps:
            if session.cancelled:
                session.status = ResearchStatus.CANCELLED
                return session
            if session.budget.is_exhausted():
                session.status = ResearchStatus.BUDGET_EXHAUSTED
                session.audit_trail.append({"stage": step.step_id, "status": "budget_exhausted"})
                return session

            session.budget.steps_used += 1
            if step.step_type == "retrieval":
                session.budget.retrieval_rounds_used += 1
                if retriever_fn:
                    items = await retriever_fn(session.raw_query, tenant_id)
                    session.evidence_items.extend(items[: session.budget.max_evidence_items])
                step.status = "completed"
                session.audit_trail.append(
                    {"stage": step.step_id, "evidence_count": len(session.evidence_items)}
                )
            elif step.step_type == "conflict_check":
                facts = [e for e in session.evidence_items if "metric" in e and "period" in e]
                session.conflicts = detect_evidence_conflicts(facts)
                step.status = "completed"
                session.audit_trail.append(
                    {"stage": step.step_id, "conflicts_detected": len(session.conflicts)}
                )
            elif step.step_type == "verification":
                decision, reason = evaluate_evidence_sufficiency(
                    compiled, session.evidence_items, session.conflicts
                )
                # Bounded corrective retrieval if insufficient and budget permits
                if (
                    decision == SufficiencyDecision.INSUFFICIENT
                    and retriever_fn
                    and session.budget.corrective_rounds_used < session.budget.max_corrective_rounds
                    and not session.budget.is_exhausted()
                ):
                    session.budget.corrective_rounds_used += 1
                    session.budget.retrieval_rounds_used += 1
                    extra = await retriever_fn(f"{session.raw_query} financial statement", tenant_id)
                    session.evidence_items.extend(extra[: session.budget.max_evidence_items])
                    decision, reason = evaluate_evidence_sufficiency(
                        compiled, session.evidence_items, session.conflicts
                    )

                for ev in session.evidence_items:
                    ev_id = str(ev.get("id") or uuid4())
                    self._truth_graph.add_node(
                        TruthGraphNode(
                            node_id=ev_id,
                            node_type="FinancialFact",
                            tenant_id=tenant_id,
                            label=str(ev.get("content", ""))[:80],
                            document_id=ev.get("document_id"),
                            version_id=ev.get("version_id"),
                        )
                    )
                    self._truth_graph.add_edge(
                        TruthGraphEdge(
                            edge_id=f"edge-{uuid4()}",
                            source_id=ev_id,
                            target_id=session.session_id,
                            edge_type="SUPPORTS",
                            tenant_id=tenant_id,
                        )
                    )

                step.status = "completed"
                if decision == SufficiencyDecision.INSUFFICIENT:
                    session.status = ResearchStatus.INSUFFICIENT_EVIDENCE
                elif decision in (SufficiencyDecision.PARTIALLY_SUFFICIENT, SufficiencyDecision.CONFLICTING):
                    session.status = ResearchStatus.PARTIALLY_COMPLETED
                else:
                    session.status = ResearchStatus.COMPLETED

                session.final_report = {
                    "session_id": session.session_id,
                    "status": session.status.value,
                    "objective": compiled.objective,
                    "sufficiency": decision.value,
                    "sufficiency_reason": reason,
                    "evidence_count": len(session.evidence_items),
                    "conflicts": [
                        {"category": c.category, "metric": c.metric, "period": c.period, "values": list(c.values)}
                        for c in session.conflicts
                    ],
                    "calculations": [
                        {"formula_id": c.formula_id, "result": str(c.result), "status": c.validation_status}
                        for c in session.calculations
                    ],
                    "citations": [e.get("id") for e in session.evidence_items if e.get("id")],
                }
            else:
                step.status = "completed"

        return session
