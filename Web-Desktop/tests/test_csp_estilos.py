"""La CSP del escritorio no permite estilos ni guiones en línea.

`style-src 'self'` descarta los atributos `style="..."` y `script-src 'self'` descarta los manejadores
`onclick`/`onchange` y los `<script>` sin `src`. Las pantallas deben usar clases de `app.css` y archivos
propios en `static/`; estas pruebas evitan que vuelva a colarse un estilo en línea que el navegador ignore.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from dshalev.app import create_app
from dshalev.config import AppConfig
from dshalev.database import Database
from dshalev.graficos import Punto, Serie, area_svg, dona_svg

CSRF_RE = re.compile(r'name="csrf"\s+value="([^"]+)"')
MANEJADOR_RE = re.compile(r"\son(?:click|change|input|submit|focus|blur|load|error|keyup|keydown)\s*=", re.I)
GUION_SIN_SRC_RE = re.compile(r"<script(?![^>]*\bsrc=)", re.I)
CSP_ESPERADA = (
    "default-src 'self'; style-src 'self'; img-src 'self' data:; script-src 'self'; object-src 'none'; "
    "base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
)


@pytest.fixture(autouse=True)
def _permitir_identidad_dev(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setenv("DSHALEV_ALLOW_DEV_IDENTITY", "1")
    # El ancla de la instalación sale de la carpeta de datos del usuario: se aísla para no leer la real.
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "localappdata"))


def _cliente(tmp_path: Path) -> TestClient:
    data = tmp_path / "DShalevData"
    data.mkdir()
    config = AppConfig(
        data_dir=data,
        settings_path=data / "portable-settings.json",
        database_path=data / "test.sqlite3",
        secret_key="test-session-secret-not-for-production-000000000000",
    )
    return TestClient(create_app(config, Database(config.database_path)))


def _token(respuesta) -> str:
    match = CSRF_RE.search(respuesta.text)
    assert match, respuesta.text[:500]
    return match.group(1)


def _entrar(client: TestClient) -> None:
    page = client.get("/configurar")
    res = client.post(
        "/configurar",
        data={
            "csrf": _token(page),
            "business_name": "Negocio Central",
            "username": "dueno",
            "password": "ContraseñaSegura2026!",
            "password_confirm": "ContraseñaSegura2026!",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    page_login = client.get("/entrar")
    res_login = client.post(
        "/entrar",
        data={
            "csrf": _token(page_login),
            "username": "dueno",
            "password": "ContraseñaSegura2026!",
        },
        follow_redirects=True,
    )
    assert res_login.status_code == 200


def test_cabecera_csp_sigue_siendo_estricta(tmp_path: Path):
    client = _cliente(tmp_path)
    res = client.get("/entrar")
    assert res.headers["content-security-policy"] == CSP_ESPERADA
    assert "unsafe-inline" not in res.headers["content-security-policy"]


def test_paginas_sin_estilos_ni_guiones_en_linea(tmp_path: Path):
    client = _cliente(tmp_path)
    _entrar(client)
    for ruta in ("/", "/licencia", "/licencia/solicitar", "/licencia/activar", "/licencia/solicitar?recupera=1"):
        res = client.get(ruta)
        assert res.status_code == 200, ruta
        html = res.text
        assert 'style="' not in html, f"{ruta}: atributo style en línea bloqueado por la CSP"
        assert not MANEJADOR_RE.search(html), f"{ruta}: manejador en línea bloqueado por la CSP"
        assert not GUION_SIN_SRC_RE.search(html), f"{ruta}: <script> sin src bloqueado por la CSP"


def test_licencia_js_se_sirve_desde_static(tmp_path: Path):
    client = _cliente(tmp_path)
    res = client.get("/static/licencia.js")
    assert res.status_code == 200
    assert "data-copiar" in res.text


def test_puntos_de_leyenda_usan_clases_de_tono():
    area = area_svg(
        [Punto("11-21", 1.0), Punto("11-22", 2.0)],
        [(Serie("Venta", "venta", tono=2), [1.0, 2.0])],
        descripcion="Ventas por día",
    )
    assert 'class="grafico-punto tono-2"' in area
    assert "style=" not in area

    dona = dona_svg(
        [("Bodega", 0.5, "10 CUP"), ("Casa", 0.5, "10 CUP")],
        descripcion="Ventas por local",
    )
    assert 'class="grafico-punto tono-1"' in dona
    assert 'class="grafico-punto tono-2"' in dona
    assert "style=" not in dona
