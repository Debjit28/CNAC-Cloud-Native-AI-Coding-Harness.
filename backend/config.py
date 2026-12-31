"""Neon env vars, loaded from the project-root .env.local (never committed)."""
"""SECURITY: Never commit, log, or share environment secrets with LLMs.""" #this for my team mates if somehow u r recruiter or from dev team ignore and carry on :)

from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field ,  SecretStr

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env.local")

class Settings(BaseSettings) :
    app_name: str="CNAC"
    local_origin : str = "http://localhost:8000"
    redis_url : str = "redis://localhost:6379"
    max_workers : int = Field(default = 5, ge = 1, le = 10) # karna padega -1 agent possible nhi hai na :]
    database_url : SecretStr
    database_url_unpooled : SecretStr
    neon_auth_base_url : str
    neon_auth_jwks_url : str
    aws_endpoint_url_s3 : str
    aws_region : str
    aws_access_key_id : SecretStr
    aws_secret_access_key : SecretStr
    bucket : str = "uploads"
    
settings=Settings()
REDIS_URL = settings.redis_url
LOCAL_ORIGIN = settings.local_origin
DATABASE_URL = settings.database_url.get_secret_value()# pooled, app traffic
DATABASE_URL_UNPOOLED = settings.database_url_unpooled.get_secret_value()
NEON_AUTH_BASE_URL = settings.neon_auth_base_url.rstrip("/")
NEON_AUTH_JWKS_URL = settings.neon_auth_jwks_url
S3_ENDPOINT = settings.aws_endpoint_url_s3
S3_REGION = settings.aws_region
S3_ACCESS_KEY = settings.aws_access_key_id.get_secret_value()
S3_SECRET_KEY = settings.aws_secret_access_key.get_secret_value()
BUCKET =  settings.bucket