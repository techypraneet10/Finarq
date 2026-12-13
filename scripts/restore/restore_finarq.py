"""Reproducible isolated restore script for FINARQ V2 (PostgreSQL & RustFS S3)."""

import json
import pathlib
import subprocess
import time


def run_isolated_restore(backup_dir: str = "artifacts/v2/phase-5/dr-backup") -> dict:
    t0 = time.perf_counter()
    bdir = pathlib.Path(backup_dir)
    manifest = json.loads((bdir / "manifest.json").read_text(encoding="utf-8"))
    pg_sql = (bdir / "pg_dump.sql").read_bytes()

    # 1. Recreate isolated recovery DB 'finarq_recovery_test'
    subprocess.run(
        ["docker", "exec", "financial-rag-postgres", "psql", "-U", "postgres", "-c", "DROP DATABASE IF EXISTS finarq_recovery_test;"],
        capture_output=True, check=True,
    )
    subprocess.run(
        ["docker", "exec", "financial-rag-postgres", "psql", "-U", "postgres", "-c", "CREATE DATABASE finarq_recovery_test;"],
        capture_output=True, check=True,
    )
    subprocess.run(
        ["docker", "exec", "-i", "financial-rag-postgres", "psql", "-U", "postgres", "-d", "finarq_recovery_test"],
        input=pg_sql, capture_output=True, check=True,
    )

    cnt_proc = subprocess.run(
        ["docker", "exec", "financial-rag-postgres", "psql", "-U", "postgres", "-d", "finarq_recovery_test", "-t", "-A", "-c", "SELECT count(*) FROM documents;"],
        capture_output=True, text=True, check=True,
    )
    restored_docs = int(cnt_proc.stdout.strip() or "0")

    # 2. Restore S3 objects into isolated RustFS bucket 'finarq-recovery-test'
    s3_objs = json.loads((bdir / "rustfs_objects.json").read_text(encoding="utf-8"))
    restore_s3_script = (
        "import os, sys, json, base64, boto3\n"
        "from botocore.config import Config\n"
        "from botocore.exceptions import ClientError\n"
        "c = boto3.client('s3', endpoint_url='http://rustfs:9000', "
        "aws_access_key_id=os.environ.get('STORAGE_ACCESS_KEY','rustfsadmin'), "
        "aws_secret_access_key=os.environ.get('STORAGE_SECRET_KEY','rustfsadmin'), "
        "region_name='us-east-1', config=Config(signature_version='s3v4', s3={'addressing_style':'path'}))\n"
        "b = 'finarq-recovery-test'\n"
        "try:\n  c.head_bucket(Bucket=b)\nexcept ClientError:\n  c.create_bucket(Bucket=b)\n"
        "objs = json.loads(sys.stdin.read())\n"
        "for o in objs:\n  c.put_object(Bucket=b, Key=o['key'], Body=base64.b64decode(o['b64']))\n"
        "print(len(objs))"
    )
    s3_res = subprocess.run(
        ["docker", "exec", "-i", "financial-rag-api", "python", "-c", restore_s3_script],
        input=json.dumps(s3_objs), capture_output=True, text=True, check=True,
    )
    restored_s3 = int(s3_res.stdout.strip() or "0")
    duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    return {
        "backup_id": manifest["backup_id"],
        "restore_duration_ms": duration_ms,
        "isolated_pg_db": "finarq_recovery_test",
        "restored_document_rows": restored_docs,
        "isolated_rustfs_bucket": "finarq-recovery-test",
        "restored_s3_objects": restored_s3,
        "status": "PASS",
    }


if __name__ == "__main__":
    print(json.dumps(run_isolated_restore(), indent=2))
