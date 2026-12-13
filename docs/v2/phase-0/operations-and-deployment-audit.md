# FINARQ V2 — Phase 0: Operations & Deployment Audit

- **Docker Compose (`docker-compose.yml`):** Defines `migration`, `api`, `worker`, `postgres` (`postgres:16-alpine`), `qdrant`, `minio`, `redis`. **NOT EXECUTED** locally because Docker Desktop daemon is not running.
- **Terraform (`infra/modules/`, `infra/environments/`):** Present in repository; `terraform apply` **NOT EXECUTED** (prohibited in Phase 0; live AWS staging remains unverified).
- **CI/CD (`.github/workflows/`):** Present in repository.
- **Health & Readiness:** `/health` and `/ready` endpoints verified live on `http://127.0.0.1:8000` returning HTTP 200.
