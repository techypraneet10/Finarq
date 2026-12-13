"""Integration tests for Phase 4 LLMOps FastAPI endpoints & tenant isolation."""

import pytest
from httpx import ASGITransport, AsyncClient

from financial_rag.main import app


@pytest.mark.asyncio
async def test_llmops_endpoints_and_tenant_feedback_isolation() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login_a = await client.post(
            "/api/v1/auth/login",
            json={"email": "tenant_a@financial.org", "password": "Password123!"},
        )
        assert login_a.status_code == 200
        headers_a = {"Authorization": f"Bearer {login_a.json()['access_token']}"}

        models = await client.get("/api/v1/llmops/models", headers=headers_a)
        assert models.status_code == 200
        assert len(models.json()["models"]) >= 2

        prompts = await client.get("/api/v1/llmops/prompts", headers=headers_a)
        assert prompts.status_code == 200

        act = await client.post(
            "/api/v1/llmops/prompts/financial_qa_grounded/activate/1.1.0", headers=headers_a
        )
        assert act.status_code == 200
        assert act.json()["status"] == "active"

        rb = await client.post(
            "/api/v1/llmops/prompts/financial_qa_grounded/rollback/1.0.0", headers=headers_a
        )
        assert rb.status_code == 200
        assert rb.json()["version"] == "1.0.0"

        gates = await client.post(
            "/api/v1/llmops/quality-gates",
            headers=headers_a,
            json={"metrics": {"recall_at_5": 0.85}, "thresholds": {"recall_at_5": 0.90}},
        )
        assert gates.status_code == 200
        assert gates.json()["passed"] is False

        fb = await client.post(
            "/api/v1/llmops/feedback",
            headers=headers_a,
            json={"session_id": "res-1", "category": "missing_evidence", "comment": "Need Q4 note"},
        )
        assert fb.status_code == 201

        login_b = await client.post(
            "/api/v1/auth/login",
            json={"email": "tenant_b@financial.org", "password": "Password123!"},
        )
        headers_b = {"Authorization": f"Bearer {login_b.json()['access_token']}"}
        fb_b = await client.get("/api/v1/llmops/feedback", headers=headers_b)
        assert fb_b.status_code == 200
        assert fb_b.json()["feedback"] == []
