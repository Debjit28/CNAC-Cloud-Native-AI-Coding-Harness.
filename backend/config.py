"""Neon env vars, loaded from the project-root .env.local (never committed)."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env.local")

DATABASE_URL = os.environ["DATABASE_URL"]                       # pooled, app traffic
DATABASE_URL_UNPOOLED = os.environ["DATABASE_URL_UNPOOLED"]     # direct, DDL/migrations
NEON_AUTH_BASE_URL = os.environ["NEON_AUTH_BASE_URL"].rstrip("/")
NEON_AUTH_JWKS_URL = os.environ["NEON_AUTH_JWKS_URL"]
S3_ENDPOINT = os.environ["AWS_ENDPOINT_URL_S3"]
S3_REGION = os.environ["AWS_REGION"]
S3_ACCESS_KEY = os.environ["AWS_ACCESS_KEY_ID"]
S3_SECRET_KEY = os.environ["AWS_SECRET_ACCESS_KEY"]
BUCKET = "uploads"
LOCAL_ORIGIN = os.getenv("ENV_VARIABLE_NAME" , "http://localhost:8000")
REDIS_URL = os.getenv("REDIS_URL" , "redis://localhost:6379")
