# FINARQ V2 — Phase 0.1: Repository Data Hygiene

## Actions Taken
1. **Untracked Runtime Tenant Data:** Executed `git rm -r --cached data/storage/tenants` to remove test-generated tenant PDFs and `.meta.json` files from Git tracking without deleting local files.
2. **Updated `.gitignore`:** Added `data/storage/tenants/` and `data/qdrant/` to `.gitignore` so future runtime-generated tenant storage and vector data are excluded from commits.
3. **Preserved Intentional Fixtures:** All intentional test fixtures under `tests/fixtures/` remain tracked and intact.

## Historical Exposure Note
- Runtime-generated test PDFs (e.g., `tenant_b_10k.pdf`, `FundA_Confidential.pdf`, `apple_10k_fy24.pdf`) were previously committed in Git history. No real secrets or `.env` files were found. Git history was **not** rewritten (per Phase 0.1 constraints).
