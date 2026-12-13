# FINARQ V2 — Historical Git Security Report

## Status: `BLOCKED_PENDING_AUTHORIZATION` (Sanitized clone verified; awaiting user authorization for remote `--force-with-lease` push)

## 1. Preflight & History Audit
- **Repository Root:** `C:/Users/Praneet/OneDrive/Desktop/Finarq`
- **Remote (`origin`):** `https://github.com/techypraneet10/finarq-financial-rag-platform.git`
- **Original Local `HEAD`:** `5189c407e6be849ac9d3ff0fbe1476b210cc0bbb` (`main`)
- **Original Remote `origin/main`:** `8ff58c94f64472e1fd2525bb8f90935f88c22f09`
- **Historical Findings (`artifacts/v2/phase-5/git-security-scan-redacted.json`):**
  - `.env` files in history: `0`
  - `.pem`, `.key`, `.tfstate` in history: `0`
  - `data/storage/tenants/`: `632` test-generated paths in commit `5189c407e6be849ac9d3ff0fbe1476b210cc0bbb` (already untracked from current index and `.gitignore`d).

## 2. Backup & Isolated Sanitization Results
- **Backup Bundle:** `C:\Users\Praneet\OneDrive\Desktop\finarq-backup-2026-12-13.bundle` (`git bundle verify` -> `okay`).
- **Disposable Clone (`%TEMP%\finarq-sanitized-clone`):** Executed `git filter-repo --path data/storage/tenants/ --invert-paths --force` (`git-filter-repo==2.47.0`).
- **Sanitized `HEAD`:** `395af40dec799ed1677a43ebc5de785aaf53e277`
- **Remaining `data/storage/tenants/` paths in sanitized history:** **`0`**
- **`git fsck --full`:** Passed (`0` errors).

## 3. Remaining Dev Dependency Advisories (`npm audit --omit=dev` = `0` prod vulns)
- All 9 npm advisories are **dev-only** (`vitest`/`vite` toolchain): `cross-spawn` (1250823, 1251546), `esbuild` (1102341), `postcss-selector-parser` (1243379), `source-map-js` (1241209), `tinypool` (1241260, 1241261), `vite` (1116229, 1120784), `vite-node`, `vitest` (1139528), `ws` (1251030).

## 4. Remote Publication Authorization Gate (STOPPED HERE)
- **Proposed Push Command (requires explicit user approval):**
  ```powershell
  git push https://github.com/techypraneet10/finarq-financial-rag-platform.git main:main --force-with-lease=main:8ff58c94f64472e1fd2525bb8f90935f88c22f09
  ```
- **Rollback Procedure:** Restore from `C:\Users\Praneet\OneDrive\Desktop\finarq-backup-2026-12-13.bundle` (`git clone C:\Users\Praneet\OneDrive\Desktop\finarq-backup-2026-12-13.bundle`).
