"""Small wrappers for the three Neon services wired into this app."""
import uuid

import boto3
import httpx
import psycopg
from botocore.config import Config as BotoConfig

from config import (
    BUCKET,
    DATABASE_URL,
    DATABASE_URL_UNPOOLED,
    LOCAL_ORIGIN,
    NEON_AUTH_BASE_URL,
    NEON_AUTH_JWKS_URL,
    S3_ACCESS_KEY,
    S3_ENDPOINT,
    S3_REGION,
    S3_SECRET_KEY,
)

DDL = """
CREATE TABLE IF NOT EXISTS neon_service_checks (
    id BIGSERIAL PRIMARY KEY,
    note TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
)
"""


def postgres_smoke() -> dict:
    """DDL on the direct URL, app read/write on the pooled URL."""
    with psycopg.connect(DATABASE_URL_UNPOOLED, connect_timeout=10) as conn:
        conn.execute(DDL)

    note = f"smoke-{uuid.uuid4().hex[:8]}"
    with psycopg.connect(DATABASE_URL, connect_timeout=10) as conn:
        conn.execute(
            "INSERT INTO neon_service_checks (note) VALUES (%s)", (note,)
        )
        row = conn.execute(
            "SELECT note FROM neon_service_checks WHERE note = %s", (note,)
        ).fetchone()
    return {"ok": row is not None, "note": row[0] if row else None}


def _s3_client():
    # Neon requires path-style addressing (the boto3 equivalent of forcePathStyle).
    return boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT,
        region_name=S3_REGION,
        aws_access_key_id=S3_ACCESS_KEY,
        aws_secret_access_key=S3_SECRET_KEY,
        config=BotoConfig(s3={"addressing_style": "path"}),
    )


def storage_smoke() -> dict:
    s3 = _s3_client()
    key = f"healthcheck/{uuid.uuid4().hex}.txt"
    body = b"neon object storage smoke test"
    s3.put_object(Bucket=BUCKET, Key=key, Body=body, ContentType="text/plain")
    got = s3.get_object(Bucket=BUCKET, Key=key)["Body"].read()
    listed = s3.list_objects_v2(Bucket=BUCKET, Prefix="healthcheck/")
    s3.delete_object(Bucket=BUCKET, Key=key)
    return {
        "ok": got == body,
        "bucket": BUCKET,
        "key": key,
        "listed": len(listed.get("Contents", [])),
    }


def auth_smoke() -> dict:
    with httpx.Client(timeout=10) as client:
        jwks = client.get(NEON_AUTH_JWKS_URL)
        session = client.get(
            f"{NEON_AUTH_BASE_URL}/get-session",
            headers={"Origin": LOCAL_ORIGIN},
        )
    return {
        "ok": jwks.status_code == 200 and session.status_code == 200,
        "jwks_status": jwks.status_code,
        "get_session_status": session.status_code,
        "anonymous_session": session.json(),
    }
