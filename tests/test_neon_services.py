"""Live smoke tests — each one talks to the real Neon service."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from neon_services import auth_smoke, postgres_smoke, storage_smoke  # noqa: E402


def test_postgres():
    assert postgres_smoke()["ok"] is True


def test_storage():
    result = storage_smoke()
    assert result["ok"] is True
    assert result["bucket"] == "uploads"


def test_auth():
    result = auth_smoke()
    assert result["ok"] is True
    assert result["anonymous_session"] is None
