"""JWT_SECRET zorunluluğu: eksik veya kısa anahtarla uygulama başlamamalı."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parent.parent
LONG = "x" * 32


def run(secret):
    env = dict(os.environ)
    env.pop("JWT_SECRET", None)
    if secret is not None:
        env["JWT_SECRET"] = secret
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = str(BACKEND)
    return subprocess.run(
        [sys.executable, "-c", "import app.security"],
        env=env,
        cwd=BACKEND,
        capture_output=True,
        text=True,
        timeout=120,
    )


@pytest.mark.parametrize("secret", [None, "", "kisa", "x" * 31])
def test_rejects_missing_or_short_secret(secret):
    result = run(secret)
    assert result.returncode != 0
    assert "JWT_SECRET" in result.stderr


def test_accepts_32_char_secret():
    result = run(LONG)
    assert result.returncode == 0, result.stderr


def test_no_secret_is_hardcoded_in_source():
    for path in (BACKEND / "app").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert "token_urlsafe(48)" not in text, path
        assert "JWT_SECRET'" not in text or "getenv" in text or "environ" in text, path
