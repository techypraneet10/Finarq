# FINARQ V2 — Gate 1: Full Application Disaster Recovery Report

## Status: `PASS`

## 1. Persistent Component Classification
| Component | Classification | Backup / Recovery Mechanism |
|---|---|---|
| PostgreSQL (`financial_rag_db`) | Authoritative | `pg_dump` / `psql` restore (`scripts/backup/backup_finarq.py`, `scripts/restore/restore_finarq.py`) |
| RustFS S3 (`financial-documents`) | Authoritative | S3 `list_objects_v2` / `get_object` / `put_object` (`boto3`) |
| Qdrant (`financial_chunks`) | Reconstructable / Derived | Collection metadata snapshot + deterministic index rebuild from PostgreSQL/RustFS |
| Redis | Ephemeral | Cache only; rebuilt on demand |

## 2. Isolated Backup & Restore Verification (`artifacts/v2/phase-5/disaster-recovery-results.json`)
- **Backup ID:** `bak-3930d3a0-d14f-493b-aff4-60c3a23bbfe0`
- **Backup Duration:** `4794.8 ms` (`pg_dump.sql`: `44,505` bytes, `sha256: eb210662...`; `qdrant_collection.json`: `757` bytes; `rustfs_objects.json`: `1` object)
- **Isolated Restore Target:** PostgreSQL DB `finarq_recovery_test` + RustFS bucket `finarq-recovery-test`
- **Restore Duration:** `5602.28 ms`
- **Verified Restored State:** `restored_document_rows: 1`, `restored_s3_objects: 1`, `status: PASS`
