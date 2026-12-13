"""Integration and E2E tests for Phase 2 Agentic Research API & Orchestrator."""

import pytest
from httpx import ASGITransport, AsyncClient

from financial_rag.application.research.orchestrator import ResearchOrchestrator
from financial_rag.domain.entities.research import ExecutionBudget, ResearchStatus
from financial_rag.main import app


@pytest.mark.asyncio
async def test_orchestrator_corrective_retrieval_and_budget_exhaustion() -> None:
    orch = ResearchOrchestrator()
    calls = 0

    async def _retriever(query: str, tenant_id: str) -> list[dict]:
        nonlocal calls
        calls += 1
        if calls == 1:
            return []
        return [{"id": "ev-corrective-1", "content": "FY2024 revenue $1,250M", "metric": "revenue", "period": "FY2024", "value": 1250}]

    s1 = orch.create_session("tenant-a", "user-1", "What was revenue in FY2024?")
    res = await orch.execute_session(s1.session_id, "tenant-a", retriever_fn=_retriever)
    assert res is not None
    assert res.status == ResearchStatus.COMPLETED
    assert res.budget.corrective_rounds_used == 1
    assert len(res.evidence_items) == 1

    # Budget exhaustion test
    s2 = orch.create_session(
        "tenant-a",
        "user-1",
        "What was revenue in FY2024?",
        budget=ExecutionBudget(max_steps=3, max_retrieval_rounds=1),
    )
    res2 = await orch.execute_session(s2.session_id, "tenant-a", retriever_fn=_retriever)
    assert res2 is not None
    assert res2.status == ResearchStatus.BUDGET_EXHAUSTED


@pytest.mark.asyncio
async def test_research_api_lifecycle_and_tenant_isolation() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login_a = await client.post(
            "/api/v1/auth/login",
            json={"email": "tenant_a@financial.org", "password": "Password123!"},
        )
        assert login_a.status_code == 200
        headers_a = {"Authorization": f"Bearer {login_a.json()['access_token']}"}

        create_resp = await client.post(
            "/api/v1/research/sessions",
            headers=headers_a,
            json={"query": "Compare AAPL revenue growth between FY2023 and FY2024"},
        )
        assert create_resp.status_code == 201
        session_id = create_resp.json()["session_id"]

        get_resp = await client.get(f"/api/v1/research/sessions/{session_id}", headers=headers_a)
        assert get_resp.status_code == 200
        assert get_resp.json()["session_id"] == session_id

        graph_resp = await client.get(
            f"/api/v1/research/sessions/{session_id}/graph", headers=headers_a
        )
        assert graph_resp.status_code == 200

        cancel_resp = await client.post(
            f"/api/v1/research/sessions/{session_id}/cancel", headers=headers_a
        )
        assert cancel_resp.status_code == 200
        assert cancel_resp.json()["status"] == "cancelled"

        # Cross-tenant IDOR check
        login_b = await client.post(
            "/api/v1/auth/login",
            json={"email": "tenant_b@financial.org", "password": "Password123!"},
        )
        headers_b = {"Authorization": f"Bearer {login_b.json()['access_token']}"}
        idor = await client.get(f"/api/v1/research/sessions/{session_id}", headers=headers_b)
        assert idor.status_code == 404
