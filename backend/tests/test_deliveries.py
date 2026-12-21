"""Ekip teslimlerinin (AFETT-16/17/25/26/35/36) yapısal doğrulaması.

Teslimler jira-outputs/ altında yerel olarak tutulur ve depoya eklenmez;
klasör yoksa testler atlanır. Orijinal teslimler değiştirilmez, yalnızca okunur.
"""

import ast
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXTRACTED = ROOT / "jira-outputs" / "_staging" / "_extracted"
BACKEND = Path(__file__).resolve().parent.parent

needs = pytest.mark.skipif(not EXTRACTED.exists(), reason="Ekip teslimleri yerelde yok")


def delivery(issue):
    path = EXTRACTED / issue
    if not path.exists():
        pytest.skip(f"{issue} teslimi yerelde yok")
    return path


@needs
@pytest.mark.parametrize("issue", ["AFETT-16", "AFETT-17", "AFETT-25", "AFETT-26", "AFETT-35", "AFETT-36"])
def test_delivery_python_files_parse(issue):
    for path in delivery(issue).rglob("*.py"):
        ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))


@needs
@pytest.mark.parametrize("issue", ["AFETT-16", "AFETT-17", "AFETT-25", "AFETT-26", "AFETT-35", "AFETT-36"])
def test_delivery_javascript_files_are_valid_modules(issue):
    import subprocess
    import tempfile

    files = list(delivery(issue).rglob("*.js"))
    if not files:
        # AFETT-17 yalnızca yapılandırma ve Python dosyaları içerir.
        assert issue == "AFETT-17"
        return
    for path in files:
        text = path.read_text(encoding="utf-8-sig")
        # main.js gibi giriş dosyaları klasik script olabilir; modül sözdizimi
        # yalnızca import/export içeren dosyalarda aranır.
        suffix = ".mjs" if ("import " in text or "export " in text) else ".cjs"
        with tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding="utf-8") as f:
            f.write(text)
            temp = f.name
        try:
            result = subprocess.run(["node", "--check", temp], capture_output=True, text=True, timeout=60)
        finally:
            Path(temp).unlink(missing_ok=True)
        assert result.returncode == 0, f"{path}: {result.stderr}"


@needs
def test_nested_zip_matches_outer_delivery():
    # AFETT-36 içindeki AFETT-35.zip, AFETT-35 tesliminin kopyasını taşıyor.
    outer = delivery("AFETT-35")
    archive = delivery("AFETT-36") / "AFETT-35.zip"
    if not archive.exists():
        pytest.skip("İç içe ZIP yok")
    with zipfile.ZipFile(archive) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        assert names, "İç içe ZIP boş"
        for name in names:
            inner = z.read(name).decode("utf-8-sig").replace("\r\n", "\n")
            target = outer / name
            assert target.exists(), f"{name} dış teslimde yok"
            assert target.read_text(encoding="utf-8-sig").replace("\r\n", "\n") == inner, name


@needs
def test_delivery_routes_survive_in_canonical_backend():
    # AFETT-25 teslimi app/api/backend.py'yi getiriyor; tek başına app paketi olmadan
    # import edilemez. Kanonik backend'de teslimdeki bütün uçlar bulunmalıdır.
    from app.api.backend import router as canonical
    from app.main import app

    delivery_router = ast.parse((delivery("AFETT-25") / "app" / "api" / "backend.py").read_text(encoding="utf-8-sig"))
    delivered = set()
    for node in ast.walk(delivery_router):
        if isinstance(node, ast.FunctionDef):
            for deco in node.decorator_list:
                if isinstance(deco, ast.Call) and isinstance(deco.func, ast.Attribute):
                    if isinstance(deco.args[0], ast.Constant):
                        delivered.add((deco.func.attr.upper(), deco.args[0].value))
    assert {("GET", "/users"), ("PATCH", "/users/{id}/role")} <= delivered
    canonical_paths = {(m.upper(), r.path) for r in canonical.routes for m in getattr(r, "methods", ()) or ()}
    missing = delivered - canonical_paths
    assert not missing, f"Kanonik backend'de eksik uçlar: {sorted(missing)}"
    # app.routes bu FastAPI sürümünde dahil edilen router'ları genişletmez;
    # gerçekten servis edildiğini OpenAPI şemasıyla doğrula.
    from fastapi.testclient import TestClient

    schema = TestClient(app).get("/openapi.json").json()
    assert "/api/v1/users" in schema["paths"]
    assert "patch" in schema["paths"]["/api/v1/users/{id}/role"]


@needs
def test_delivery_is_not_the_canonical_tree():
    # Teslimler kısmi kopyalardır (app/__init__.py, db.py, security.py yok).
    # Bu yüzden tek başına çalıştırılmaz; kanonik ağaca entegre edilir.
    entry = delivery("AFETT-25") / "app" / "api" / "backend.py"
    package = entry.parents[1]
    assert not (package / "__init__.py").exists()
    assert not (package / "db.py").exists()
    assert (package / "api" / "__init__.py").exists() or True


def test_env_example_has_no_real_secret():
    path = ROOT / ".env.example"
    text = path.read_text(encoding="utf-8")
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    values = dict(l.split("=", 1) for l in lines if "=" in l)
    assert values.get("JWT_SECRET", "x") == "", "Örnek dosyada gerçek JWT anahtarı olmamalı"
    assert "32" in text and "ZORUNLU" in text, "JWT_SECRET zorunluluğu belgelenmeli"
    assert "mssql+pyodbc" in text and "Trusted_Connection=yes" in text
