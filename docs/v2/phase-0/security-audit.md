# FINARQ V2 — Phase 0: Security & Tenant-Isolation Audit

## Automated Security & Tenant Isolation
- **Pytest Security Suite:** `tests/integration/test_phase10_security_and_idor.py` and tenant-isolation tests passed as part of the 353/353 passing `pytest` run.
- **Evaluation Security Metrics:** `Prompt Injection Resistance: 1.0000`, `Tenant Isolation Violation Rate: 0.0000` (fixture-based).

## Git-Tracked Secret & Artifact Scan
Command: `git ls-files | Select-String -Pattern "(\.env$|\.pem$|\.key$|\.tfstate|\.db$|\.sqlite|data/storage/tenants)"`
- **Secrets (`.env`, `.pem`, `.key`, `.tfstate`, `.db`, `.sqlite`):** None tracked in Git.
- **Finding SEC-01 (Medium):** `data/storage/tenants/` contains numerous test-generated tenant PDFs and `.meta.json` files that are **tracked in Git** (e.g. `tenant_b_10k.pdf`, `FundA_Confidential.pdf`, `apple_10k_fy24.pdf`). These should be untracked and added to `.gitignore`.
- **Finding SEC-02 (Informational):** Local dev `.env` uses `LLM_PROVIDER=mock`, `EMBEDDING_PROVIDER=mock`, `PARSER_OCR_PROVIDER=mock`, and `SECURITY_AUTH_DISABLED_DEV=false`.
