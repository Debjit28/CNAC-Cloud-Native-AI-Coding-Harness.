"""FastAPI app: health checks for each Neon service + a transparent Auth proxy."""
import httpx
from fastapi import FastAPI, Request, Response

from config import NEON_AUTH_BASE_URL
from neon_services import auth_smoke, postgres_smoke, storage_smoke

app = FastAPI(title="CNAC Neon wiring")

AUTH_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE"]
HOP_BY_HOP = {"host", "content-length", "connection", "content-encoding", "transfer-encoding"}


@app.get("/")
def root():
    return {"services": ["postgres", "auth", "object-storage"]}


@app.get("/health/postgres")
def health_postgres():
    return postgres_smoke()


@app.get("/health/storage")
def health_storage():
    return storage_smoke()


@app.get("/health/auth")
def health_auth():
    return auth_smoke()


@app.api_route("/api/auth/{path:path}", methods=AUTH_METHODS)
async def auth_proxy(path: str, request: Request):
    """Forward Better Auth calls so the browser uses a same-origin client."""
    headers = {k: v for k, v in request.headers.items() if k.lower() not in HOP_BY_HOP}
    async with httpx.AsyncClient(timeout=15) as client:
        upstream = await client.request(
            request.method,
            f"{NEON_AUTH_BASE_URL}/{path}",
            params=dict(request.query_params),
            content=await request.body(),
            headers=headers,
        )
    response = Response(content=upstream.content, status_code=upstream.status_code)
    # Append raw headers so multiple Set-Cookie values are not collapsed.
    for key, value in upstream.headers.multi_items():
        if key.lower() not in HOP_BY_HOP:
            response.raw_headers.append(
                (key.lower().encode("latin-1"), value.encode("latin-1"))
            )
    return response
