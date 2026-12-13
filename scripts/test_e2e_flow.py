import os
import sys
import time

sys.path.insert(0, os.path.abspath("."))

import httpx
from tests.fixtures.pdf_fixtures import create_sample_10k_pdf

def test_full_flow():
    client = httpx.Client(base_url="http://127.0.0.1:8000", timeout=30.0)

    # 1. Login
    login_resp = client.post("/api/v1/auth/login", json={"email": "tenant_a@financial.org", "password": "Password123!"})
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("[E2E 1/6] Login successful. Tenant:", login_resp.json()["tenant_id"])

    # 2. Upload Document
    pdf_bytes = create_sample_10k_pdf()
    files = {"file": ("acme_10k_2023.pdf", pdf_bytes, "application/pdf")}
    upload_resp = client.post("/api/v1/documents", headers=headers, files=files)
    assert upload_resp.status_code == 202, f"Upload failed: {upload_resp.text}"
    doc_data = upload_resp.json()
    doc_id = doc_data["document_id"]
    job_id = doc_data["job_id"]
    print(f"[E2E 2/6] Upload accepted. doc_id={doc_id}, job_id={job_id}")

    # 3. Check / wait for Ingestion Job to complete
    max_wait = 30
    for _ in range(max_wait):
        job_resp = client.get(f"/api/v1/documents/jobs/{job_id}", headers=headers)
        status = str(job_resp.json().get("status", "")).lower()
        if status in ("completed", "failed"):
            break
        time.sleep(1)

    print(f"[E2E 3/6] Ingestion job finished with status: {status}")
    assert status == "completed", f"Ingestion did not complete: {job_resp.json()}"

    # 4. Check chunks
    chunks_resp = client.get(f"/api/v1/documents/{doc_id}/chunks", headers=headers)
    assert chunks_resp.status_code == 200
    chunks = chunks_resp.json()
    chunk_list = chunks if isinstance(chunks, list) else chunks.get("items", [])
    print(f"[E2E 4/6] Extracted chunks count: {len(chunk_list)}")

    # 5. Hybrid Retrieval Search
    query = "What were total current assets and cash equivalents in 2023?"
    retrieval_resp = client.post(
        "/api/v1/retrieval/search",
        headers=headers,
        json={"query": query, "strategy": "hybrid", "top_k": 5},
    )
    assert retrieval_resp.status_code == 200
    retrieval_data = retrieval_resp.json()
    print(f"[E2E 5/6] Retrieval results returned: {len(retrieval_data.get('results', []))} candidates")

    # 6. Generate Grounded Financial Answer
    answer_resp = client.post(
        "/api/v1/answers",
        headers=headers,
        json={"query": query, "document_ids": [doc_id]},
    )
    assert answer_resp.status_code == 200, f"Answer failed ({answer_resp.status_code}): {answer_resp.text}"
    answer_data = answer_resp.json()
    print(f"[E2E 6/6] Answer generation successful:")
    print(f"       Answer preview: {answer_data.get('answer', '')[:100]}...")
    print(f"       Grounding status: {answer_data.get('validation_status')}")
    print(f"       Citations count: {len(answer_data.get('citations', []))}")

    # 7. Verify Multi-tenant Isolation
    login_b = client.post("/api/v1/auth/login", json={"email": "tenant_b@financial.org", "password": "Password123!"})
    token_b = login_b.json()["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}
    blocked_resp = client.get(f"/api/v1/documents/{doc_id}", headers=headers_b)
    print(f"[E2E Multi-Tenant] Tenant B access to Tenant A doc status code: {blocked_resp.status_code} (Expected 404/403)")
    assert blocked_resp.status_code in (403, 404)
    print("\n>>> ALL END-TO-END RAG & MULTI-TENANT CHECKS PASSED PERFECTLY! <<<\n")

if __name__ == "__main__":
    test_full_flow()
