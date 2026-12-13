"""Reproducible backup script for FINARQ V2 (PostgreSQL, RustFS S3, Qdrant metadata)."""

import hashlib
import json
import pathlib
import subprocess
import time
import urllib.request
from datetime import UTC, datetime
from uuid import uuid4


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_backup(output_dir: str = "artifacts/v2/phase-5/dr-backup") -> dict:
    t0 = time.perf_counter()
    backup_id = f"bak-{uuid4()}"
    out = pathlib.Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    # 1. PostgreSQL dump
    pg_proc = subprocess.run(
        ["docker", "exec", "financial-rag-postgres", "pg_dump", "-U", "postgres", "-d", "financial_rag_db"],
        capture_output=True,
        check=True,
    )
    pg_path = out / "pg_dump.sql"
    pg_path.write_bytes(pg_proc.stdout)

    # 2. Qdrant collection metadata
    with urllib.request.urlopen("http://127.0.0.1:6333/collections/financial_chunks", timeout=10) as resp:
        qdrant_bytes = resp.read()
    qdrant_path = out / "qdrant_collection.json"
    qdrant_path.write_bytes(qdrant_bytes)

    # 3. RustFS S3 object export via financial-rag-api container
    s3_script = (
        "import os, json, base64, boto3; from botocore.config import Config; "
        "c = boto3.client('s3', endpoint_url='http://rustfs:9000', "
        "aws_access_key_id=os.environ.get('STORAGE_ACCESS_KEY','rustfsadmin'), "
        "aws_secret_access_key=os.environ.get('STORAGE_SECRET_KEY','rustfsadmin'), "
        "region_name='us-east-1', config=Config(signature_version='s3v4', s3={'addressing_style':'path'})); "
        "b = os.environ.get('STORAGE_BUCKET_DOCUMENTS','financial-documents'); "
        "objs = c.list_objects_v2(Bucket=b).get('Contents', []); "
        "out = [{'key': o['Key'], 'size': o['Size'], 'b64': base64.b64encode(c.get_object(Bucket=b, Key=o['Key'])['Body'].read()).decode()} for o in objs[:20]]; "
        "print(json.dumps(out))"
    )
    s3_proc = subprocess.run(
        ["docker", "exec", "financial-rag-api", "python", "-c", s3_script],
        capture_output=True,
        text=True,
        check=True,
    )
    s3_path = out / "rustfs_objects.json"
    s3_path.write_text(s3_proc.stdout, encoding="utf-8")
    s3_objs = json.loads(s3_proc.stdout)

    duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    manifest = {
        "backup_id": backup_id,
        "timestamp": datetime.now(UTC).isoformat(),
        "app_version": "v2.0.0-rc1",
        "backup_duration_ms": duration_ms,
        "components": {
            "postgresql": {"file": str(pg_path), "bytes": len(pg_proc.stdout), "sha256": sha256_bytes(pg_proc.stdout)},
            "qdrant": {"file": str(qdrant_path), "bytes": len(qdrant_bytes), "sha256": sha256_bytes(qdrant_bytes)},
            "rustfs": {"file": str(s3_path), "object_count": len(s3_objs)},
        },
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    print(json.dumps(run_backup(), indent=2))
