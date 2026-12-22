"""
Motor de evaluación automática (estilo LeetCode) para los 8 ejercicios
de programación del Comisionado de Transparencia de Canarias.
Ejecuta el código del usuario en un subproceso aislado con timeout.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import time
from typing import Any

from warmup_problems import WARMUP_PROBLEMS, warmup_harness

CORE_PROBLEMS: list[dict[str, Any]] = [
    {
        "id": 1,
        "slug": "motor-itcanarias",
        "titulo": "1. Motor de cálculo ITCanarias y top-3 peores",
        "dificultad": "Fácil",
        "modulo": "Módulo 2 · Metodología ITCanarias",
        "firma": "def evaluar_entidad(datos: dict) -> dict:",
        "descripcion": (
            "Implementa la función <code>evaluar_entidad(datos)</code> que recibe un diccionario con las claves "
            "<code>obligaciones</code> (lista de dicts con <code>codigo</code>, <code>nombre</code>, <code>contenido</code>, "
            "<code>actualizacion</code>, <code>reutilizacion</code>, <code>forma</code>, <code>accesibilidad</code> en rango 0..100), "
            "<code>ics</code> (dict con <code>accesibilidad_web</code>, <code>lugar</code>, <code>estructura</code>, <code>buscador</code> en 0..100) "
            "e <code>itv</code> (float en 0.0..1.0)."
        ),
        "requisitos": [
            "Regla bloqueante: si <code>contenido == 0</code>, esa obligación puntúa <code>0.0</code> (se anulan los demás criterios).",
            "Pesos ICIO: Contenido 40 %, Actualización 30 %, Reutilización 20 %, Forma 5 %, Accesibilidad 5 % (dividido entre 100 para escala 0..1).",
            "<code>ICIO</code> es la media aritmética de todas las obligaciones; <code>ICS</code> es la suma de los 4 bloques dividida entre 400.",
            "<code>ICPA = (ICIO * 7) + (ICS * 3)</code> e <code>ITCanarias = min(10.0, ICPA + ITV)</code>.",
            "Devuelve un dict con <code>icio</code>, <code>ics</code>, <code>icpa</code>, <code>itv</code>, <code>itcanarias</code> y <code>top_3_peores</code> (lista ordenada ascendentemente por <code>nota</code>, con al menos <code>codigo</code> y <code>nota</code>).",
        ],
        "ejemplo": (
            "Input: 4 obligaciones (una con contenido=0), ICS=(100,100,50,50), ITV=0.5\n"
            "Output esperado: itcanarias ajustado a <=10.0 y top_3_peores empezando por el ítem con nota 0.0"
        ),
        "pistas": [
            "No olvides dividir entre 100.0 al calcular cada ítem del ICIO, y entre 400.0 para el ICS.",
            "Usa <code>sorted(resultados_items, key=lambda x: x['nota'])[:3]</code> para obtener el top 3.",
        ],
        "plantilla": textwrap.dedent('''\
            def evaluar_entidad(datos: dict) -> dict:
                # Tu código aquí
                pass
        '''),
        "solucion": textwrap.dedent('''\
            def evaluar_entidad(datos: dict) -> dict:
                resultados_items = []
                for ob in datos["obligaciones"]:
                    c = ob["contenido"]
                    if c == 0:
                        nota = 0.0
                    else:
                        nota = (
                            c * 0.40
                            + ob["actualizacion"] * 0.30
                            + ob["reutilizacion"] * 0.20
                            + ob["forma"] * 0.05
                            + ob["accesibilidad"] * 0.05
                        ) / 100.0
                    resultados_items.append({
                        "codigo": ob["codigo"],
                        "nombre": ob["nombre"],
                        "nota": round(nota, 4),
                        "bloqueado_por_contenido": (c == 0),
                    })

                icio = sum(x["nota"] for x in resultados_items) / len(resultados_items)
                ics_vals = datos["ics"]
                ics = (
                    ics_vals["accesibilidad_web"]
                    + ics_vals["lugar"]
                    + ics_vals["estructura"]
                    + ics_vals["buscador"]
                ) / 400.0
                icpa = (icio * 7.0) + (ics * 3.0)
                itv = datos.get("itv", 0.0)
                itcanarias = min(10.0, icpa + itv)

                peores = sorted(resultados_items, key=lambda x: x["nota"])[:3]
                return {
                    "icio": round(icio, 4),
                    "ics": round(ics, 4),
                    "icpa": round(icpa, 2),
                    "itv": round(itv, 2),
                    "itcanarias": round(itcanarias, 2),
                    "top_3_peores": peores,
                }
        '''),
    },
    {
        "id": 2,
        "slug": "semaforo-urls-async",
        "titulo": "2. Verificador asíncrono de URLs (semáforo T-Canaria)",
        "dificultad": "Media",
        "modulo": "Módulo 3 & 5 · Comprobador HTTP",
        "firma": "async def verificar_lote(urls: list[str], salida_csv: str = 'verificacion_urls.csv') -> list[dict]:",
        "descripcion": (
            "Implementa la función asíncrona <code>verificar_lote(urls, salida_csv)</code> con <code>asyncio</code> y "
            "<code>aiohttp</code> (concurrencia máx. 5, timeout 10s). El juez levantará un servidor HTTP local real "
            "con rutas 200 OK, redirecciones múltiples, 403 (WAF), 404 (roto) y conexión caída."
        ),
        "requisitos": [
            "<code>VERDE</code>: HTTP <code>200..299</code>, menos de 2 redirecciones y <code>Content-Type</code> válido (<code>text/html</code>, <code>application/pdf</code>, <code>text/csv</code>, <code>application/json</code>, <code>application/vnd.oasis.opendocument.spreadsheet</code>).",
            "<code>AMBAR</code>: HTTP 200 con <code>>= 2</code> redirecciones o <code>Content-Type</code> genérico (ej. <code>application/octet-stream</code>).",
            "<code>ROJO</code>: HTTP <code>>= 400</code> (403, 404, 5xx), timeout o error de conexión.",
            "Cada dict devuelto debe incluir <code>url</code>, <code>estado_semaforo</code>, <code>status_http</code>, <code>redirecciones</code>, <code>content_type</code>, <code>detalle</code>.",
            "Debe escribir el fichero CSV en <code>salida_csv</code> con esas 6 columnas.",
        ],
        "ejemplo": (
            "Input: ['http://127.0.0.1:PORT/ok.csv', 'http://127.0.0.1:PORT/redir1', 'http://127.0.0.1:PORT/waf']\n"
            "Output: estados ['VERDE', 'AMBAR', 'ROJO'] y CSV generado."
        ),
        "pistas": [
            "Usa <code>asyncio.Semaphore(5)</code> y <code>aiohttp.ClientTimeout(total=10)</code>.",
            "En <code>aiohttp</code>, el número de redirecciones es <code>len(resp.history)</code>.",
        ],
        "plantilla": textwrap.dedent('''\
            import asyncio
            import csv
            import aiohttp

            async def verificar_lote(urls: list[str], salida_csv: str = "verificacion_urls.csv") -> list[dict]:
                # Tu código aquí
                pass
        '''),
        "solucion": textwrap.dedent('''\
            import asyncio
            import csv
            import aiohttp

            FORMATOS_VALIDOS = (
                "text/html",
                "application/pdf",
                "text/csv",
                "application/json",
                "application/vnd.oasis.opendocument.spreadsheet",
            )

            async def comprobar_url(session: aiohttp.ClientSession, sem: asyncio.Semaphore, url: str) -> dict:
                async with sem:
                    try:
                        async with session.get(url, allow_redirects=True) as resp:
                            ctype = resp.headers.get("Content-Type", "").split(";")[0].strip().lower()
                            redirs = len(resp.history)
                            if resp.status >= 400:
                                estado = "ROJO"
                                detalle = f"HTTP {resp.status}"
                            elif redirs >= 2 or ctype not in FORMATOS_VALIDOS:
                                estado = "AMBAR"
                                detalle = f"Redirecciones={redirs}, Content-Type={ctype}"
                            else:
                                estado = "VERDE"
                                detalle = "OK"
                            return {
                                "url": url,
                                "estado_semaforo": estado,
                                "status_http": resp.status,
                                "redirecciones": redirs,
                                "content_type": ctype,
                                "detalle": detalle,
                            }
                    except Exception as exc:
                        return {
                            "url": url,
                            "estado_semaforo": "ROJO",
                            "status_http": "",
                            "redirecciones": 0,
                            "content_type": "",
                            "detalle": f"{type(exc).__name__}: {exc}",
                        }

            async def verificar_lote(urls: list[str], salida_csv: str = "verificacion_urls.csv") -> list[dict]:
                sem = asyncio.Semaphore(5)
                timeout = aiohttp.ClientTimeout(total=10)
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    resultados = await asyncio.gather(*(comprobar_url(session, sem, u) for u in urls))
                with open(salida_csv, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=["url", "estado_semaforo", "status_http", "redirecciones", "content_type", "detalle"])
                    writer.writeheader()
                    writer.writerows(resultados)
                return list(resultados)
        '''),
    },
    {
        "id": 3,
        "slug": "detector-opendata",
        "titulo": "3. Clasificador Open Data por bytes mágicos",
        "dificultad": "Media",
        "modulo": "Módulo 2 & 5 · Reutilización (20 %)",
        "firma": "def detectar_formato_reutilizable(data: bytes, filename: str = '') -> dict:",
        "descripcion": (
            "Implementa <code>detectar_formato_reutilizable(data, filename)</code> para inspeccionar el contenido real "
            "(bytes mágicos y estructura interna) sin dejarte engañar por extensiones falsas."
        ),
        "requisitos": [
            "Devuelve un dict con <code>formato</code> (str), <code>nivel</code> (int 0..3) y <code>reutilizable</code> (bool).",
            "<code>PDF</code> (<code>%PDF-</code>): si contiene operadores de texto/fuente (<code>BT</code>/<code>ET</code> o <code>/Font</code>) -> <code>nivel=1</code>, <code>reutilizable=False</code>; si es escaneado/imagen -> <code>nivel=0</code>, <code>reutilizable=False</code>.",
            "<code>ZIP</code> (<code>PK\\x03\\x04</code>): inspeccionar con <code>zipfile</code>; si es <code>ODS</code> (<code>mimetype</code> con <code>opendocument.spreadsheet</code>) -> <code>nivel=3, reutilizable=True</code>; si es <code>XLSX</code> (<code>xl/workbook.xml</code>) -> <code>nivel=2, reutilizable=True</code>.",
            "<code>JSON</code>, <code>XML</code> y <code>CSV</code> válido (>=2 filas con >=2 columnas uniformes con ',' o ';') -> <code>nivel=3, reutilizable=True</code>.",
            "<code>HTML</code> -> <code>nivel=1, reutilizable=False</code>.",
        ],
        "ejemplo": (
            "Input: bytes reales de un .ods renombrado a 'archivo.pdf'\n"
            "Output: {'formato': 'ODS', 'nivel': 3, 'reutilizable': True}"
        ),
        "pistas": [
            "Recuerda comprobar <code>PK\\x03\\x04</code> antes de decodificar como UTF-8.",
            "Para CSV, exige al menos 2 líneas con el mismo número de columnas (>=2) para no confundir texto plano.",
        ],
        "plantilla": textwrap.dedent('''\
            import csv
            import io
            import json
            import zipfile

            def detectar_formato_reutilizable(data: bytes, filename: str = "") -> dict:
                # Tu código aquí
                pass
        '''),
        "solucion": textwrap.dedent('''\
            import csv
            import io
            import json
            import zipfile

            def detectar_formato_reutilizable(data: bytes, filename: str = "") -> dict:
                head = data[:2048].lstrip()
                if head.startswith(b"%PDF-"):
                    tiene_texto = (b"BT" in data and b"ET" in data) or (b"/Font" in data)
                    if tiene_texto:
                        return {"formato": "PDF_TEXTO", "nivel": 1, "reutilizable": False}
                    return {"formato": "PDF_ESCANEADO", "nivel": 0, "reutilizable": False}

                if data[:4] == b"PK\\x03\\x04":
                    try:
                        with zipfile.ZipFile(io.BytesIO(data)) as zf:
                            names = set(zf.namelist())
                            if "mimetype" in names and b"opendocument.spreadsheet" in zf.read("mimetype"):
                                return {"formato": "ODS", "nivel": 3, "reutilizable": True}
                            if "xl/workbook.xml" in names:
                                return {"formato": "XLSX", "nivel": 2, "reutilizable": True}
                    except zipfile.BadZipFile:
                        pass

                texto = data.decode("utf-8", errors="replace").lstrip()
                if texto.startswith("{") or texto.startswith("["):
                    try:
                        json.loads(texto)
                        return {"formato": "JSON", "nivel": 3, "reutilizable": True}
                    except json.JSONDecodeError:
                        pass

                lower = texto[:500].lower()
                if lower.startswith("<?xml") or (lower.startswith("<") and "<html" not in lower and "<!doctype html" not in lower):
                    return {"formato": "XML", "nivel": 3, "reutilizable": True}
                if "<html" in lower or "<!doctype html" in lower:
                    return {"formato": "HTML", "nivel": 1, "reutilizable": False}

                lineas = [ln for ln in texto.splitlines() if ln.strip()][:10]
                if len(lineas) >= 2:
                    for sep in (",", ";"):
                        filas = list(csv.reader(lineas, delimiter=sep))
                        anchos = {len(r) for r in filas}
                        if len(anchos) == 1 and next(iter(anchos)) >= 2:
                            return {"formato": f"CSV({sep})", "nivel": 3, "reutilizable": True}

                return {"formato": f"DESCONOCIDO({filename})", "nivel": 0, "reutilizable": False}
        '''),
    },
    {
        "id": 4,
        "slug": "cliente-api-tcanaria",
        "titulo": "4. Cliente REST apientidades/v1 (JWT, RFC 7807, Chunking)",
        "dificultad": "Difícil",
        "modulo": "Módulo 5 · API REST T-Canaria",
        "firma": "class TCanariaClient:\n    def __init__(self, base_url: str, api_key: str): ...",
        "descripcion": (
            "Implementa <code>TCanariaClient</code> para interactuar con la API de T-Canaria. El juez levantará un servidor "
            "simulado de <code>apientidades/v1</code> que verificará cabeceras, caducidad de JWT, parseo RFC 7807 y chunking."
        ),
        "requisitos": [
            "<code>authenticate()</code> llama a <code>POST /auth</code> con <code>{\"apiKey\": ...}</code> y guarda token + expiración.",
            "<code>ensure_token()</code> renueva automáticamente con <code>POST /auth/refresh</code> si quedan menos de 120 segundos.",
            "Cada petición envía <code>Authorization: Bearer &lt;token&gt;</code>, <code>X-Correlation-ID</code> (UUID válido) y <code>X-Api-Version: 1.0</code>.",
            "Ante HTTP error con JSON <strong>RFC 7807</strong> (<code>status</code>, <code>title</code>, <code>detail</code>), lanza excepción incluyendo esos campos y el <code>X-Correlation-ID</code>.",
            "<code>enviar_derecho_acceso(declaracion_id, estado_actual, datos_generales, celdas)</code>: rechaza con <code>ValueError</code> si <code>estado_actual not in (1, 4)</code>, <code>len(urlFormulario) &gt; 750</code>, <code>len(aclaraciones) &gt; 5000</code> o celda fuera de <code>0..999999</code>; y divide <code>celdas</code> en lotes de máximo <strong>2.000 ítems</strong>.",
        ],
        "ejemplo": (
            "Input: enviar_derecho_acceso(..., estado_actual=1, celdas=[4.500 ítems])\n"
            "Output: 3 llamadas PUT /declaraciones/{id}/derecho-acceso de 2000, 2000 y 500 ítems."
        ),
        "pistas": [
            "Evita recursión infinita cuando <code>ensure_token()</code> llame a <code>/auth/refresh</code>.",
            "Valida las entradas antes de emitir cualquier petición HTTP para ahorrar tráfico.",
        ],
        "plantilla": textwrap.dedent('''\
            import json
            import time
            import uuid
            import urllib.error
            import urllib.request

            class TCanariaClient:
                def __init__(self, base_url: str, api_key: str):
                    self.base_url = base_url.rstrip("/")
                    self.api_key = api_key
                    self.token = None
                    self.expires_at = 0.0

                def authenticate(self):
                    pass

                def ensure_token(self):
                    pass

                def enviar_derecho_acceso(self, declaracion_id: int, estado_actual: int,
                                          datos_generales: dict, celdas: list[dict]) -> list[dict]:
                    pass
        '''),
        "solucion": textwrap.dedent('''\
            import json
            import time
            import uuid
            import urllib.error
            import urllib.request

            class TCanariaApiError(RuntimeError):
                def __init__(self, status: int, title: str, detail: str, correlation_id: str):
                    super().__init__(f"[{status}] {title}: {detail} (X-Correlation-ID={correlation_id})")
                    self.status = status
                    self.title = title
                    self.detail = detail
                    self.correlation_id = correlation_id

            class TCanariaClient:
                def __init__(self, base_url: str, api_key: str):
                    self.base_url = base_url.rstrip("/")
                    self.api_key = api_key
                    self.token = None
                    self.expires_at = 0.0

                def _request(self, method: str, path: str, body: dict | None = None, auth: bool = True) -> dict:
                    if auth:
                        self.ensure_token()
                    corr_id = str(uuid.uuid4())
                    headers = {
                        "Accept": "application/json",
                        "Content-Type": "application/json",
                        "X-Correlation-ID": corr_id,
                        "X-Api-Version": "1.0",
                    }
                    if auth and self.token:
                        headers["Authorization"] = f"Bearer {self.token}"

                    payload = json.dumps(body).encode("utf-8") if body is not None else None
                    req = urllib.request.Request(f"{self.base_url}{path}", data=payload, headers=headers, method=method)
                    try:
                        with urllib.request.urlopen(req, timeout=15) as resp:
                            raw = resp.read().decode("utf-8")
                            return json.loads(raw) if raw else {}
                    except urllib.error.HTTPError as e:
                        raw = e.read().decode("utf-8", errors="replace")
                        try:
                            problem = json.loads(raw)
                        except json.JSONDecodeError:
                            problem = {"title": e.reason, "detail": raw}
                        raise TCanariaApiError(
                            status=problem.get("status", e.code),
                            title=problem.get("title", "Error HTTP"),
                            detail=problem.get("detail", raw),
                            correlation_id=corr_id,
                        ) from e

                def authenticate(self):
                    res = self._request("POST", "/auth", {"apiKey": self.api_key}, auth=False)
                    self.token = res["token"]
                    self.expires_at = time.time() + int(res.get("expiresIn", 3600))

                def ensure_token(self):
                    if not self.token:
                        self.authenticate()
                    elif self.expires_at - time.time() < 120:
                        corr_id = str(uuid.uuid4())
                        req = urllib.request.Request(
                            f"{self.base_url}/auth/refresh",
                            method="POST",
                            headers={
                                "Authorization": f"Bearer {self.token}",
                                "X-Correlation-ID": corr_id,
                                "X-Api-Version": "1.0",
                            },
                        )
                        with urllib.request.urlopen(req, timeout=15) as resp:
                            res = json.loads(resp.read().decode("utf-8"))
                            self.token = res["token"]
                            self.expires_at = time.time() + int(res.get("expiresIn", 3600))

                def enviar_derecho_acceso(self, declaracion_id: int, estado_actual: int,
                                          datos_generales: dict, celdas: list[dict]) -> list[dict]:
                    if estado_actual not in (1, 4):
                        raise ValueError(f"Estado {estado_actual} no editable; solo se permite 1 o 4.")
                    if len(datos_generales.get("urlFormulario", "")) > 750:
                        raise ValueError("urlFormulario supera 750 caracteres.")
                    if len(datos_generales.get("aclaraciones", "")) > 5000:
                        raise ValueError("aclaraciones supera 5000 caracteres.")
                    for c in celdas:
                        if not (0 <= int(c["valor"]) <= 999999):
                            raise ValueError(f"Valor fuera de rango [0, 999999]: {c}")
                    respuestas = []
                    for i in range(0, max(1, len(celdas)), 2000):
                        lote = celdas[i : i + 2000]
                        body = {**datos_generales, "celdas": lote}
                        respuestas.append(self._request("PUT", f"/declaraciones/{declaracion_id}/derecho-acceso", body))
                    return respuestas
        '''),
    },
    {
        "id": 5,
        "slug": "auditor-html-ics",
        "titulo": "5. Auditor HTML: fechas futuras, buscador y accesibilidad",
        "dificultad": "Fácil",
        "modulo": "Módulo 2 & 4 · Soporte Web (ICS)",
        "firma": "def auditar_html(html: str, fecha_referencia: date) -> dict:",
        "descripcion": (
            "Implementa <code>auditar_html(html, fecha_referencia)</code> con <code>html.parser</code> y <code>re</code> "
            "para verificar fechas de actualización y elementos clave del ICS."
        ),
        "requisitos": [
            "Extrae fechas en formato <code>YYYY-MM-DD</code> y <code>DD/MM/YYYY</code> del texto visible (ignora fechas inválidas como <code>31/02/2026</code>).",
            "<code>ultima_fecha_valida</code>: string ISO (<code>YYYY-MM-DD</code>) de la fecha más reciente <code><= fecha_referencia</code> (o <code>None</code>).",
            "<code>fechas_futuras_detectadas</code>: lista de strings ISO con cualquier fecha <code>> fecha_referencia</code>.",
            "<code>tiene_buscador_ics</code>: <code>True</code> si detecta <code>&lt;input type=\"search\"&gt;</code>, <code>role=\"search\"</code> o <code>&lt;input&gt;</code> con <code>name</code> en <code>{'q','s','search','buscar'}</code>.",
            "<code>tiene_declaracion_accesibilidad_ics</code>: <code>True</code> si hay un <code>&lt;a&gt;</code> cuyo <code>href</code> o texto contenga <code>accesibilidad</code>.",
        ],
        "ejemplo": (
            "Input: '<p>Actualizado 10/12/2026</p><input type=\"search\"><a href=\"/accesibilidad\">Accesibilidad</a>'\n"
            "Output: {'ultima_fecha_valida': '2026-12-10', 'fechas_futuras_detectadas': [], 'tiene_buscador_ics': True, 'tiene_declaracion_accesibilidad_ics': True}"
        ),
        "pistas": [
            "Ten cuidado con atributos en mayúsculas o espacios alrededor de texto dentro de <code>&lt;a&gt;...&lt;/a&gt;</code>.",
        ],
        "plantilla": textwrap.dedent('''\
            from datetime import date, datetime
            from html.parser import HTMLParser
            import re

            def auditar_html(html: str, fecha_referencia: date) -> dict:
                # Tu código aquí
                pass
        '''),
        "solucion": textwrap.dedent('''\
            from datetime import date, datetime
            from html.parser import HTMLParser
            import re

            class PortalAuditParser(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.text_chunks = []
                    self.tiene_buscador = False
                    self.tiene_enlace_accesibilidad = False
                    self._in_a = False
                    self._current_href = ""
                    self._current_a_text = []

                def handle_starttag(self, tag, attrs):
                    d = {k.lower(): (v or "") for k, v in attrs}
                    if tag == "input" and d.get("type", "").lower() == "search":
                        self.tiene_buscador = True
                    if tag == "input" and d.get("name", "").lower() in {"q", "s", "search", "buscar"}:
                        self.tiene_buscador = True
                    if d.get("role", "").lower() == "search":
                        self.tiene_buscador = True
                    if tag == "a":
                        self._in_a = True
                        self._current_href = d.get("href", "").lower()
                        self._current_a_text = []

                def handle_endtag(self, tag):
                    if tag == "a" and self._in_a:
                        txt = "".join(self._current_a_text).lower()
                        if "accesibilidad" in self._current_href or "accesibilidad" in txt:
                            self.tiene_enlace_accesibilidad = True
                        self._in_a = False

                def handle_data(self, data):
                    self.text_chunks.append(data)
                    if self._in_a:
                        self._current_a_text.append(data)

            def auditar_html(html: str, fecha_referencia: date) -> dict:
                parser = PortalAuditParser()
                parser.feed(html)
                texto = " ".join(parser.text_chunks)
                fechas_validas, fechas_futuras = [], []
                for m in re.finditer(r"\\b(\\d{4}-\\d{2}-\\d{2}|\\d{2}/\\d{2}/\\d{4})\\b", texto):
                    raw = m.group(1)
                    fmt = "%Y-%m-%d" if "-" in raw else "%d/%m/%Y"
                    try:
                        f = datetime.strptime(raw, fmt).date()
                    except ValueError:
                        continue
                    if f > fecha_referencia:
                        fechas_futuras.append(f.isoformat())
                    else:
                        fechas_validas.append(f)
                return {
                    "ultima_fecha_valida": max(fechas_validas).isoformat() if fechas_validas else None,
                    "fechas_futuras_detectadas": fechas_futuras,
                    "tiene_buscador_ics": parser.tiene_buscador,
                    "tiene_declaracion_accesibilidad_ics": parser.tiene_enlace_accesibilidad,
                }
        '''),
    },
    {
        "id": 6,
        "slug": "analitica-ckan-efecto-techo",
        "titulo": "6. Analítica CKAN: caídas ocultas por efecto techo",
        "dificultad": "Fácil",
        "modulo": "Módulo 5 & 6 · CKAN & Power BI",
        "firma": "def analizar_caidas_ocultas(campana_a: list[dict], campana_b: list[dict]) -> list[dict]:",
        "descripcion": (
            "Cruza dos campañas históricas exportadas de CKAN (<code>campana_a</code> y <code>campana_b</code>, listas de dicts "
            "con <code>cif, nombre, icio, ics, itv</code>) para detectar entidades cuya nota real cayó pero quedaron ocultas por el tope en 10."
        ),
        "requisitos": [
            "Calcula <code>icpa = icio*7 + ics*3</code> e <code>itcanarias = min(10.0, icpa + itv)</code> en ambas campañas.",
            "Cruza por <code>cif</code> ignorando de forma segura entidades que solo existan en una campaña.",
            "Devuelve los registros donde <code>delta_icpa <= -0.50</code> y <code>abs(delta_itcanarias) < 0.10</code>.",
            "Cada elemento devuelto debe tener <code>cif</code>, <code>nombre</code>, <code>delta_icpa</code>, <code>delta_itcanarias</code> (redondeados a 2 decimales).",
        ],
        "ejemplo": (
            "Entidad X: Campaña A (ICIO=0.98, ICS=1.00, ITV=0.80 -> ICPA=9.86, ITC=10.00)\n"
            "Campaña B (ICIO=0.90, ICS=0.95, ITV=0.90 -> ICPA=9.15, ITC=10.00) -> delta_icpa=-0.71, delta_itc=0.0 -> DETECTADA"
        ),
        "pistas": [
            "Construye primero un diccionario indexado por <code>cif</code> para cruzar en O(N).",
        ],
        "plantilla": textwrap.dedent('''\
            def analizar_caidas_ocultas(campana_a: list[dict], campana_b: list[dict]) -> list[dict]:
                # Tu código aquí
                pass
        '''),
        "solucion": textwrap.dedent('''\
            def analizar_caidas_ocultas(campana_a: list[dict], campana_b: list[dict]) -> list[dict]:
                def calc(r):
                    icpa = float(r["icio"]) * 7.0 + float(r["ics"]) * 3.0
                    itc = min(10.0, icpa + float(r["itv"]))
                    return icpa, itc

                idx_a = {r["cif"]: calc(r) for r in campana_a}
                ocultas = []
                for rb in campana_b:
                    cif = rb["cif"]
                    if cif not in idx_a:
                        continue
                    icpa_a, itc_a = idx_a[cif]
                    icpa_b, itc_b = calc(rb)
                    delta_icpa = icpa_b - icpa_a
                    delta_itc = itc_b - itc_a
                    if delta_icpa <= -0.50 and abs(delta_itc) < 0.10:
                        ocultas.append({
                            "cif": cif,
                            "nombre": rb["nombre"],
                            "delta_icpa": round(delta_icpa, 2),
                            "delta_itcanarias": round(delta_itc, 2),
                            "itc_a": round(itc_a, 2),
                            "itc_b": round(itc_b, 2),
                        })
                return ocultas
        '''),
    },
    {
        "id": 7,
        "slug": "validador-ckan-dcat",
        "titulo": "7. Validador de metadatos DCAT-AP / CKAN",
        "dificultad": "Fácil",
        "modulo": "Módulo 5 · Datos Abiertos",
        "firma": "def validar_dataset_ckan(meta: dict) -> list[str]:",
        "descripcion": (
            "Valida la calidad de un diccionario de metadatos de dataset antes de publicarlo en el CKAN del Comisionado."
        ),
        "requisitos": [
            "Campos obligatorios no vacíos: <code>name</code>, <code>title</code>, <code>notes</code>, <code>license_id</code>, <code>author</code>.",
            "<code>name</code> debe cumplir el patrón slug <code>^[a-z0-9-]+$</code>.",
            "<code>resources</code> debe contener al menos 1 recurso.",
            "Cada recurso exige: <code>url</code> empezando por <code>https://</code>, <code>format</code> en <code>{'CSV','JSON','ODS','XML','PDF'}</code>, <code>description</code> no vacía y <code>last_modified</code> válido en formato <code>YYYY-MM-DD</code>.",
            "Coherencia: si la URL termina en <code>.csv</code>, <code>.json</code>, <code>.ods</code>, <code>.xml</code> o <code>.pdf</code>, debe coincidir con <code>format</code>.",
        ],
        "ejemplo": (
            "Input: meta válido -> []\n"
            "Input: url='https://ejemplo.es/datos.csv' con format='JSON' -> lista con >=1 error"
        ),
        "pistas": [
            "Devuelve siempre una lista de strings; <code>[]</code> significa dataset válido.",
        ],
        "plantilla": textwrap.dedent('''\
            from datetime import datetime
            import re

            def validar_dataset_ckan(meta: dict) -> list[str]:
                # Tu código aquí
                pass
        '''),
        "solucion": textwrap.dedent('''\
            from datetime import datetime
            import re

            FORMATOS_PERMITIDOS = {"CSV", "JSON", "ODS", "XML", "PDF"}

            def validar_dataset_ckan(meta: dict) -> list[str]:
                errores = []
                for campo in ("name", "title", "notes", "license_id", "author"):
                    if not str(meta.get(campo, "")).strip():
                        errores.append(f"Falta campo obligatorio: {campo}")
                if meta.get("name") and not re.fullmatch(r"[a-z0-9-]+", str(meta["name"])):
                    errores.append("El campo 'name' debe ser un slug [a-z0-9-]+.")
                recursos = meta.get("resources") or []
                if not recursos:
                    errores.append("Debe existir al menos un recurso en 'resources'.")
                for idx, res in enumerate(recursos):
                    url = str(res.get("url", ""))
                    fmt = str(res.get("format", "")).upper()
                    if not url.startswith("https://"):
                        errores.append(f"Recurso {idx}: URL debe usar HTTPS.")
                    if fmt not in FORMATOS_PERMITIDOS:
                        errores.append(f"Recurso {idx}: formato '{fmt}' no permitido.")
                    if not str(res.get("description", "")).strip():
                        errores.append(f"Recurso {idx}: falta description.")
                    lm = str(res.get("last_modified", ""))
                    try:
                        datetime.strptime(lm[:10], "%Y-%m-%d")
                    except ValueError:
                        errores.append(f"Recurso {idx}: last_modified '{lm}' inválido.")
                    ext = url.lower().rsplit(".", 1)[-1] if "." in url else ""
                    if ext in {"csv", "json", "ods", "xml", "pdf"} and ext.upper() != fmt:
                        errores.append(f"Recurso {idx}: extensión .{ext} no coincide con format={fmt}.")
                return errores
        '''),
    },
    {
        "id": 8,
        "slug": "auditor-integrador",
        "titulo": "8. Pipeline integrador de pre-auditoría de portal",
        "dificultad": "Media",
        "modulo": "Módulo 6 · Integración E2E",
        "firma": "def auditar_portal(portal: dict, fecha_referencia: date) -> dict:",
        "descripcion": (
            "Integra la lógica de auditoría de contenido, formatos y fechas en una función <code>auditar_portal(portal, fecha_referencia)</code> "
            "que genere el diagnóstico técnico de cada ítem de un portal simulado."
        ),
        "requisitos": [
            "<code>portal</code> incluye <code>entidad</code> (str) e <code>items</code> (lista de dicts con <code>codigo</code>, <code>nombre</code>, <code>contenido</code> 0..100, <code>html</code> y <code>archivo_bytes</code> en bytes o str).",
            "Clasifica cada ítem como <code>INCIDENCIA</code> si <code>contenido == 0</code> o si su HTML contiene alguna fecha futura (<code>&gt; fecha_referencia</code>).",
            "Clasifica como <code>MEJORABLE</code> si no es incidencia pero el formato no es nivel 3 (CSV/JSON/XML/ODS) o falta fecha de actualización válida en el HTML.",
            "Clasifica como <code>OK</code> si tiene contenido, fecha válida (no futura) y formato reutilizable nivel 3.",
            "Devuelve un dict con <code>entidad</code>, <code>resumen</code> (<code>{'OK': int, 'MEJORABLE': int, 'INCIDENCIA': int}</code>) e <code>items</code> (lista con <code>codigo</code>, <code>estado</code> y <code>ultima_fecha</code>).",
        ],
        "ejemplo": (
            "Input: 3 ítems (uno con CSV+fecha OK, uno con PDF texto, uno con fecha futura)\n"
            "Output: resumen {'OK': 1, 'MEJORABLE': 1, 'INCIDENCIA': 1}"
        ),
        "pistas": [
            "Si <code>archivo_bytes</code> viene como <code>str</code>, conviértelo con <code>.encode('utf-8')</code>.",
            "Reutiliza las mismas reglas de fechas y bytes mágicos de los ejercicios 3 y 5.",
        ],
        "plantilla": textwrap.dedent('''\
            from datetime import date, datetime
            import csv
            import io
            import json
            import re
            import zipfile

            def auditar_portal(portal: dict, fecha_referencia: date) -> dict:
                # Tu código aquí
                pass
        '''),
        "solucion": textwrap.dedent('''\
            from datetime import date, datetime
            import csv
            import io
            import json
            import re
            import zipfile

            def _nivel_formato(raw) -> int:
                data = raw.encode("utf-8") if isinstance(raw, str) else raw
                if data[:5] == b"%PDF-":
                    return 1 if ((b"BT" in data and b"ET" in data) or b"/Font" in data) else 0
                if data[:4] == b"PK\\x03\\x04":
                    try:
                        with zipfile.ZipFile(io.BytesIO(data)) as zf:
                            names = set(zf.namelist())
                            if "mimetype" in names and b"opendocument.spreadsheet" in zf.read("mimetype"):
                                return 3
                            if "xl/workbook.xml" in names:
                                return 2
                    except Exception:
                        return 0
                txt = data.decode("utf-8", errors="replace").lstrip()
                if txt.startswith("{") or txt.startswith("["):
                    try:
                        json.loads(txt)
                        return 3
                    except Exception:
                        pass
                if txt.lower().startswith("<?xml"):
                    return 3
                lineas = [ln for ln in txt.splitlines() if ln.strip()][:10]
                if len(lineas) >= 2:
                    for sep in (",", ";"):
                        filas = list(csv.reader(lineas, delimiter=sep))
                        anchos = {len(r) for r in filas}
                        if len(anchos) == 1 and next(iter(anchos)) >= 2:
                            return 3
                return 1 if "<html" in txt.lower() else 0

            def auditar_portal(portal: dict, fecha_referencia: date) -> dict:
                resumen = {"OK": 0, "MEJORABLE": 0, "INCIDENCIA": 0}
                salida = []
                for it in portal["items"]:
                    nivel = _nivel_formato(it["archivo_bytes"])
                    validas, futuras = [], []
                    for m in re.finditer(r"\\b(\\d{4}-\\d{2}-\\d{2}|\\d{2}/\\d{2}/\\d{4})\\b", it["html"]):
                        raw = m.group(1)
                        try:
                            f = datetime.strptime(raw, "%Y-%m-%d" if "-" in raw else "%d/%m/%Y").date()
                        except ValueError:
                            continue
                        (futuras if f > fecha_referencia else validas).append(f)
                    ultima = max(validas).isoformat() if validas else None
                    if it["contenido"] == 0 or futuras:
                        estado = "INCIDENCIA"
                    elif nivel < 3 or not ultima:
                        estado = "MEJORABLE"
                    else:
                        estado = "OK"
                    resumen[estado] += 1
                    salida.append({"codigo": it["codigo"], "estado": estado, "ultima_fecha": ultima})
                return {"entidad": portal["entidad"], "resumen": resumen, "items": salida}
        '''),
    },
]

for _p in CORE_PROBLEMS:
    _p["nivel"] = 1 if _p["id"] in (1, 5, 6, 7) else 2

PROBLEMS: list[dict[str, Any]] = [*WARMUP_PROBLEMS, *CORE_PROBLEMS]


def _harness_for(problem_id: int) -> str:
    """Genera el script de pruebas unitarias ponderadas (total 100 pts) para cada ejercicio."""
    wh = warmup_harness(problem_id)
    if wh is not None:
        return wh
    if problem_id == 1:
        return textwrap.dedent('''\
            CASES = []

            def run():
                # T1: Calculo normal (25 pts)
                d1 = {
                    "obligaciones": [
                        {"codigo": "OB1", "nombre": "Organigrama", "contenido": 100, "actualizacion": 100, "reutilizacion": 100, "forma": 100, "accesibilidad": 100},
                        {"codigo": "OB2", "nombre": "Contratos", "contenido": 85, "actualizacion": 100, "reutilizacion": 50, "forma": 100, "accesibilidad": 100},
                    ],
                    "ics": {"accesibilidad_web": 50, "lugar": 100, "estructura": 100, "buscador": 0},
                    "itv": 0.60,
                }
                r1 = evaluar_entidad(d1)
                # OB1=1.0, OB2=0.84 -> ICIO=0.92; ICS=0.625; ICPA=0.92*7+0.625*3=8.315; ITC=8.915 -> 8.92
                ok1 = abs(r1["icio"] - 0.92) < 1e-3 and abs(r1["ics"] - 0.625) < 1e-3 and abs(r1["itcanarias"] - 8.92) <= 0.02
                CASES.append({"nombre": "Cálculo normal ICIO + ICS + ICPA + ITV", "puntos": 25, "ok": ok1, "detalle": f"Obtenido={r1}"})

                # T2: Regla bloqueante contenido == 0 (25 pts)
                d2 = {
                    "obligaciones": [
                        {"codigo": "OB_VACIA", "nombre": "Subvenciones", "contenido": 0, "actualizacion": 100, "reutilizacion": 100, "forma": 100, "accesibilidad": 100},
                    ],
                    "ics": {"accesibilidad_web": 100, "lugar": 100, "estructura": 100, "buscador": 100},
                    "itv": 0.0,
                }
                r2 = evaluar_entidad(d2)
                ok2 = r2["icio"] == 0.0 and abs(r2["icpa"] - 3.0) < 1e-3 and abs(r2["itcanarias"] - 3.0) < 1e-3
                CASES.append({"nombre": "Regla bloqueante contenido == 0", "puntos": 25, "ok": ok2, "detalle": f"ICIO={r2['icio']}, ICPA={r2['icpa']}"})

                # T3: Tope en 10.0 con ITV (25 pts)
                d3 = {
                    "obligaciones": [
                        {"codigo": "OB1", "nombre": "Presupuestos", "contenido": 100, "actualizacion": 100, "reutilizacion": 100, "forma": 100, "accesibilidad": 100},
                    ],
                    "ics": {"accesibilidad_web": 100, "lugar": 100, "estructura": 100, "buscador": 100},
                    "itv": 0.85,
                }
                r3 = evaluar_entidad(d3)
                ok3 = r3["itcanarias"] == 10.0 and r3["icpa"] == 10.0
                CASES.append({"nombre": "Ajuste al tope máximo 10.0", "puntos": 25, "ok": ok3, "detalle": f"ITCanarias={r3['itcanarias']}"})

                # T4: Ranking top 3 peores (25 pts)
                d4 = {
                    "obligaciones": [
                        {"codigo": "A", "nombre": "A", "contenido": 100, "actualizacion": 100, "reutilizacion": 100, "forma": 100, "accesibilidad": 100},
                        {"codigo": "B", "nombre": "B", "contenido": 50, "actualizacion": 50, "reutilizacion": 50, "forma": 50, "accesibilidad": 50},
                        {"codigo": "C", "nombre": "C", "contenido": 0, "actualizacion": 100, "reutilizacion": 100, "forma": 100, "accesibilidad": 100},
                        {"codigo": "D", "nombre": "D", "contenido": 80, "actualizacion": 0, "reutilizacion": 0, "forma": 0, "accesibilidad": 0},
                    ],
                    "ics": {"accesibilidad_web": 100, "lugar": 100, "estructura": 100, "buscador": 100},
                    "itv": 0.0,
                }
                r4 = evaluar_entidad(d4)
                codes = [x["codigo"] for x in r4["top_3_peores"]]
                ok4 = codes == ["C", "D", "B"]
                CASES.append({"nombre": "Top 3 peores obligaciones ordenadas", "puntos": 25, "ok": ok4, "detalle": f"Orden={codes} (esperado=['C', 'D', 'B'])"})
        ''')
    if problem_id == 2:
        return textwrap.dedent('''\
            import asyncio, csv, os, tempfile, threading
            from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

            class MockHandler(BaseHTTPRequestHandler):
                def log_message(self, *args): pass
                def do_GET(self):
                    if self.path == "/ok.csv":
                        self.send_response(200)
                        self.send_header("Content-Type", "text/csv; charset=utf-8")
                        self.end_headers()
                        self.wfile.write(b"a,b\\n1,2\\n")
                    elif self.path == "/ok.html":
                        self.send_response(200)
                        self.send_header("Content-Type", "text/html")
                        self.end_headers()
                        self.wfile.write(b"<html></html>")
                    elif self.path == "/bin":
                        self.send_response(200)
                        self.send_header("Content-Type", "application/octet-stream")
                        self.end_headers()
                        self.wfile.write(b"bin")
                    elif self.path == "/r1":
                        self.send_response(302)
                        self.send_header("Location", "/r2")
                        self.end_headers()
                    elif self.path == "/r2":
                        self.send_response(302)
                        self.send_header("Location", "/ok.html")
                        self.end_headers()
                    elif self.path == "/waf":
                        self.send_response(403)
                        self.end_headers()
                        self.wfile.write(b"Checking your browser...")
                    else:
                        self.send_response(404)
                        self.end_headers()

            CASES = []
            def run():
                srv = ThreadingHTTPServer(("127.0.0.1", 0), MockHandler)
                port = srv.server_address[1]
                th = threading.Thread(target=srv.serve_forever, daemon=True)
                th.start()
                tmp_csv = os.path.join(tempfile.gettempdir(), f"tcan_u_{os.getpid()}.csv")
                try:
                    urls = [
                        f"http://127.0.0.1:{port}/ok.csv",
                        f"http://127.0.0.1:{port}/r1",
                        f"http://127.0.0.1:{port}/bin",
                        f"http://127.0.0.1:{port}/waf",
                        f"http://127.0.0.1:{port}/roto",
                        "http://127.0.0.1:1/caido",
                    ]
                    res = asyncio.run(verificar_lote(urls, tmp_csv))
                    by_u = {x["url"]: x for x in res}
                    c1 = by_u[urls[0]]["estado_semaforo"] == "VERDE"
                    CASES.append({"nombre": "URL directa CSV -> VERDE", "puntos": 20, "ok": c1, "detalle": str(by_u.get(urls[0]))})
                    c2 = by_u[urls[1]]["estado_semaforo"] == "AMBAR" and by_u[urls[1]]["redirecciones"] >= 2
                    CASES.append({"nombre": "Cadena >=2 redirecciones -> AMBAR", "puntos": 20, "ok": c2, "detalle": str(by_u.get(urls[1]))})
                    c3 = by_u[urls[2]]["estado_semaforo"] == "AMBAR"
                    CASES.append({"nombre": "Content-Type genérico -> AMBAR", "puntos": 20, "ok": c3, "detalle": str(by_u.get(urls[2]))})
                    c4 = by_u[urls[3]]["estado_semaforo"] == "ROJO" and by_u[urls[4]]["estado_semaforo"] == "ROJO" and by_u[urls[5]]["estado_semaforo"] == "ROJO"
                    CASES.append({"nombre": "403 WAF, 404 roto y puerto caído -> ROJO", "puntos": 20, "ok": c4, "detalle": f"403={by_u[urls[3]]['estado_semaforo']}, 404={by_u[urls[4]]['estado_semaforo']}, err={by_u[urls[5]]['estado_semaforo']}"})
                    c5 = False
                    if os.path.exists(tmp_csv):
                        with open(tmp_csv, encoding="utf-8") as f:
                            rows = list(csv.DictReader(f))
                            c5 = len(rows) == 6 and {"url", "estado_semaforo", "status_http", "redirecciones", "content_type", "detalle"}.issubset(rows[0].keys())
                    CASES.append({"nombre": "Exportación CSV con 6 columnas", "puntos": 20, "ok": c5, "detalle": f"Filas CSV={len(rows) if c5 else 0}"})
                finally:
                    srv.shutdown()
                    if os.path.exists(tmp_csv):
                        os.remove(tmp_csv)
        ''')
    if problem_id == 3:
        return textwrap.dedent('''\
            import io, zipfile
            CASES = []
            def _make_ods():
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w") as z:
                    z.writestr("mimetype", "application/vnd.oasis.opendocument.spreadsheet")
                    z.writestr("content.xml", "<office:document-content/>")
                return buf.getvalue()
            def _make_xlsx():
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w") as z:
                    z.writestr("xl/workbook.xml", "<workbook/>")
                return buf.getvalue()

            def run():
                r_scan = detectar_formato_reutilizable(b"%PDF-1.4\\n1 0 obj << /Subtype /Image >> stream\\nxxxx\\nendstream", "scan.pdf")
                CASES.append({"nombre": "PDF escaneado sin texto -> nivel 0", "puntos": 20, "ok": r_scan["nivel"] == 0 and r_scan["reutilizable"] is False, "detalle": str(r_scan)})

                r_pdf = detectar_formato_reutilizable(b"%PDF-1.4\\n1 0 obj << /Font << /F1 2 0 R >> >> BT (Hola) ET", "doc.pdf")
                CASES.append({"nombre": "PDF con texto -> nivel 1", "puntos": 20, "ok": r_pdf["nivel"] == 1 and r_pdf["reutilizable"] is False, "detalle": str(r_pdf)})

                r_ods = detectar_formato_reutilizable(_make_ods(), "engano.pdf")
                CASES.append({"nombre": "ZIP ODS (ignora extensión .pdf) -> nivel 3", "puntos": 20, "ok": r_ods["formato"] == "ODS" and r_ods["nivel"] == 3 and r_ods["reutilizable"] is True, "detalle": str(r_ods)})

                r_xlsx = detectar_formato_reutilizable(_make_xlsx(), "hoja.xlsx")
                CASES.append({"nombre": "ZIP XLSX -> nivel 2", "puntos": 20, "ok": r_xlsx["formato"] == "XLSX" and r_xlsx["nivel"] == 2 and r_xlsx["reutilizable"] is True, "detalle": str(r_xlsx)})

                r_csv = detectar_formato_reutilizable(b"id;nombre;importe\\n1;A;100\\n2;B;200\\n", "tabla.txt")
                r_json = detectar_formato_reutilizable(b'{"items": [1, 2]}', "api.bin")
                ok5 = r_csv["nivel"] == 3 and r_csv["reutilizable"] is True and r_json["formato"] == "JSON" and r_json["nivel"] == 3
                CASES.append({"nombre": "CSV (;) y JSON reales -> nivel 3", "puntos": 20, "ok": ok5, "detalle": f"CSV={r_csv}, JSON={r_json}"})
        ''')
    if problem_id == 4:
        return textwrap.dedent('''\
            import json, threading, time, uuid
            from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

            LOG_REQ = []
            class ApiMock(BaseHTTPRequestHandler):
                def log_message(self, *args): pass
                def do_POST(self):
                    ln = int(self.headers.get("Content-Length", 0))
                    body = json.loads(self.rfile.read(ln).decode("utf-8")) if ln else {}
                    LOG_REQ.append({"method": "POST", "path": self.path, "headers": dict(self.headers), "body": body})
                    if self.path == "/auth":
                        self.send_response(200)
                        self.send_header("Content-Type", "application/json")
                        self.end_headers()
                        self.wfile.write(json.dumps({"token": "jwt-1", "expiresIn": 3600}).encode())
                    elif self.path == "/auth/refresh":
                        if self.headers.get("Authorization") != "Bearer jwt-1":
                            self.send_response(401)
                            self.end_headers()
                            return
                        self.send_response(200)
                        self.send_header("Content-Type", "application/json")
                        self.end_headers()
                        self.wfile.write(json.dumps({"token": "jwt-2", "expiresIn": 3600}).encode())
                    else:
                        self.send_response(404)
                        self.end_headers()

                def do_PUT(self):
                    ln = int(self.headers.get("Content-Length", 0))
                    body = json.loads(self.rfile.read(ln).decode("utf-8")) if ln else {}
                    LOG_REQ.append({"method": "PUT", "path": self.path, "headers": dict(self.headers), "len_celdas": len(body.get("celdas", []))})
                    if "999" in self.path:
                        self.send_response(422)
                        self.send_header("Content-Type", "application/problem+json")
                        self.end_headers()
                        self.wfile.write(json.dumps({"status": 422, "title": "Validation Error", "detail": "Declaracion cerrada"}).encode())
                        return
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"ok": True, "recibidas": len(body.get("celdas", []))}).encode())

            CASES = []
            def run():
                srv = ThreadingHTTPServer(("127.0.0.1", 0), ApiMock)
                port = srv.server_address[1]
                threading.Thread(target=srv.serve_forever, daemon=True).start()
                try:
                    cli = TCanariaClient(f"http://127.0.0.1:{port}", "secret-key")
                    cli.authenticate()
                    ok1 = cli.token == "jwt-1"
                    CASES.append({"nombre": "POST /auth obtiene JWT", "puntos": 20, "ok": ok1, "detalle": f"token={cli.token}"})

                    # Simular que caduca en 30s -> debe refrescar
                    cli.expires_at = time.time() + 30
                    celdas = [{"fila": i, "valor": i} for i in range(4500)]
                    cli.enviar_derecho_acceso(42, 1, {"urlFormulario": "https://ej.es/da", "aclaraciones": "ok"}, celdas)
                    puts = [x for x in LOG_REQ if x["method"] == "PUT" and "/42/" in x["path"]]
                    sizes = [p["len_celdas"] for p in puts]
                    ok2 = cli.token == "jwt-2" and any(x["path"] == "/auth/refresh" for x in LOG_REQ)
                    CASES.append({"nombre": "Renovación automática /auth/refresh (<120s)", "puntos": 20, "ok": ok2, "detalle": f"token={cli.token}"})

                    ok3 = sizes == [2000, 2000, 500]
                    CASES.append({"nombre": "Chunking de 4.500 celdas en lotes <=2.000", "puntos": 20, "ok": ok3, "detalle": f"Lotes={sizes}"})

                    hdrs = {k.lower(): v for k, v in puts[0]["headers"].items()}
                    try:
                        uuid.UUID(hdrs.get("x-correlation-id", ""))
                        valid_uuid = True
                    except Exception:
                        valid_uuid = False
                    ok4 = hdrs.get("authorization") == "Bearer jwt-2" and hdrs.get("x-api-version") == "1.0" and valid_uuid
                    CASES.append({"nombre": "Cabeceras Bearer, X-Correlation-ID UUID y X-Api-Version", "puntos": 20, "ok": ok4, "detalle": f"ver={hdrs.get('x-api-version')}, uuid_ok={valid_uuid}"})

                    # Validacion de estado != (1,4) + RFC 7807
                    blocked_state = False
                    try:
                        cli.enviar_derecho_acceso(42, 3, {"urlFormulario": "https://ej.es"}, [{"valor": 1}])
                    except ValueError:
                        blocked_state = True
                    rfc_ok = False
                    try:
                        cli.enviar_derecho_acceso(999, 1, {"urlFormulario": "https://ej.es"}, [{"valor": 1}])
                    except Exception as ex:
                        s = str(ex)
                        rfc_ok = "422" in s and "Validation Error" in s and "Declaracion cerrada" in s
                    CASES.append({"nombre": "Bloqueo estado != (1,4) y parseo RFC 7807", "puntos": 20, "ok": blocked_state and rfc_ok, "detalle": f"estado_bloqueado={blocked_state}, rfc7807={rfc_ok}"})
                finally:
                    srv.shutdown()
        ''')
    if problem_id == 5:
        return textwrap.dedent('''\
            from datetime import date
            CASES = []
            def run():
                ref = date(2026, 12, 11)
                h1 = '<header><form role="search"><input name="q"></form></header><p>Act: 01/11/2026 y 2026-12-10</p><a href="/declaracion-accesibilidad">Accesibilidad</a>'
                r1 = auditar_html(h1, ref)
                ok1 = r1["ultima_fecha_valida"] == "2026-12-10" and r1["fechas_futuras_detectadas"] == []
                CASES.append({"nombre": "Extrae última fecha válida (DD/MM/YYYY y ISO)", "puntos": 25, "ok": ok1, "detalle": str(r1)})

                h2 = '<p>Fecha inválida 31/02/2026 y futura 2027-02-01 y válida 05/12/2026</p>'
                r2 = auditar_html(h2, ref)
                ok2 = r2["ultima_fecha_valida"] == "2026-12-05" and r2["fechas_futuras_detectadas"] == ["2027-02-01"]
                CASES.append({"nombre": "Detecta fechas futuras e ignora fechas imposibles", "puntos": 25, "ok": ok2, "detalle": str(r2)})

                ok3 = r1["tiene_buscador_ics"] is True and auditar_html('<input type="text" name="email">', ref)["tiene_buscador_ics"] is False
                CASES.append({"nombre": "Detección correcta de buscador interno (ICS)", "puntos": 25, "ok": ok3, "detalle": f"con={r1['tiene_buscador_ics']}"})

                ok4 = r1["tiene_declaracion_accesibilidad_ics"] is True and auditar_html('<a href="/contacto">Contacto</a>', ref)["tiene_declaracion_accesibilidad_ics"] is False
                CASES.append({"nombre": "Detección de Declaración de Accesibilidad (ICS)", "puntos": 25, "ok": ok4, "detalle": f"con={r1['tiene_declaracion_accesibilidad_ics']}"})
        ''')
    if problem_id == 6:
        return textwrap.dedent('''\
            CASES = []
            def run():
                a = [
                    {"cif": "P1", "nombre": "Ayto Techo", "icio": 0.98, "ics": 1.00, "itv": 0.80},   # icpa=9.86, itc=10.0
                    {"cif": "P2", "nombre": "Ayto Visible", "icio": 0.80, "ics": 1.00, "itv": 0.00}, # icpa=8.60, itc=8.60
                    {"cif": "P3", "nombre": "Ayto Leve", "icio": 0.95, "ics": 0.90, "itv": 0.90},    # icpa=9.35, itc=10.0
                    {"cif": "P4", "nombre": "Solo A", "icio": 0.90, "ics": 0.90, "itv": 0.0},
                ]
                b = [
                    {"cif": "P1", "nombre": "Ayto Techo", "icio": 0.90, "ics": 0.95, "itv": 0.90},   # icpa=9.15 (-0.71), itc=10.0 (0.0) -> OCULTA
                    {"cif": "P2", "nombre": "Ayto Visible", "icio": 0.70, "ics": 1.00, "itv": 0.00}, # icpa=7.90 (-0.70), itc=7.90 (-0.70) -> NO oculta
                    {"cif": "P3", "nombre": "Ayto Leve", "icio": 0.92, "ics": 0.90, "itv": 0.90},    # icpa=9.14 (-0.21) -> leve
                    {"cif": "P5", "nombre": "Solo B", "icio": 0.90, "ics": 0.90, "itv": 0.0},
                ]
                res = analizar_caidas_ocultas(a, b)
                ok1 = len(res) == 1 and res[0]["cif"] == "P1"
                CASES.append({"nombre": "Detecta caída oculta por efecto techo (P1)", "puntos": 40, "ok": ok1, "detalle": str(res)})
                ok2 = ok1 and abs(res[0]["delta_icpa"] - (-0.71)) < 0.02 and abs(res[0]["delta_itcanarias"]) < 0.01
                CASES.append({"nombre": "Cálculo exacto de delta_icpa y delta_itcanarias", "puntos": 30, "ok": ok2, "detalle": str(res[0] if res else None)})
                CASES.append({"nombre": "Descarta caídas visibles (P2), leves (P3) y no emparejadas (P4/P5)", "puntos": 30, "ok": ok1, "detalle": f"Total detectadas={len(res)}"})
        ''')
    if problem_id == 7:
        return textwrap.dedent('''\
            CASES = []
            def run():
                valid = {
                    "name": "evaluacion-itcanarias-2025",
                    "title": "Evaluación ITCanarias 2025",
                    "notes": "Serie histórica de puntuaciones.",
                    "license_id": "cc-by",
                    "author": "Comisionado de Transparencia",
                    "resources": [{
                        "url": "https://datos.transparenciacanarias.org/2025.csv",
                        "format": "CSV",
                        "description": "Resultados en CSV",
                        "last_modified": "2026-12-01",
                    }],
                }
                e1 = validar_dataset_ckan(valid)
                CASES.append({"nombre": "Dataset DCAT-AP válido -> 0 errores", "puntos": 25, "ok": e1 == [], "detalle": str(e1)})

                bad_slug = {**valid, "name": "Mal Slug!", "author": ""}
                e2 = validar_dataset_ckan(bad_slug)
                CASES.append({"nombre": "Detecta slug inválido y campo vacío", "puntos": 25, "ok": len(e2) >= 2, "detalle": str(e2)})

                bad_res = {**valid, "resources": [{"url": "http://no-https.es/a.exe", "format": "EXE", "description": "", "last_modified": "no-fecha"}]}
                e3 = validar_dataset_ckan(bad_res)
                CASES.append({"nombre": "Detecta HTTP sin TLS, formato prohibido y fecha inválida", "puntos": 25, "ok": len(e3) >= 3, "detalle": str(e3)})

                mismatch = {**valid, "resources": [{**valid["resources"][0], "format": "JSON"}]}
                e4 = validar_dataset_ckan(mismatch)
                CASES.append({"nombre": "Detecta incoherencia extensión .csv vs format=JSON", "puntos": 25, "ok": len(e4) >= 1, "detalle": str(e4)})
        ''')
    if problem_id == 8:
        return textwrap.dedent('''\
            from datetime import date
            CASES = []
            def run():
                portal = {
                    "entidad": "Ayuntamiento de Prueba",
                    "items": [
                        {"codigo": "I1", "nombre": "Contratos", "contenido": 100, "html": "<p>Act 2026-12-01</p>", "archivo_bytes": "a,b\\n1,2\\n"},
                        {"codigo": "I2", "nombre": "Convenios", "contenido": 100, "html": "<p>Act 2026-11-15</p>", "archivo_bytes": b"%PDF-1.4\\n/Font BT (texto) ET"},
                        {"codigo": "I3", "nombre": "Subvenciones", "contenido": 0, "html": "<p>Act 2026-12-01</p>", "archivo_bytes": "a,b\\n1,2\\n"},
                        {"codigo": "I4", "nombre": "Presupuestos", "contenido": 100, "html": "<p>Act 2028-01-01</p>", "archivo_bytes": '{"x":1}'},
                        {"codigo": "I5", "nombre": "Retribuciones", "contenido": 100, "html": "<p>Sin fecha</p>", "archivo_bytes": '{"x":1}'},
                    ],
                }
                res = auditar_portal(portal, date(2026, 12, 11))
                by_c = {x["codigo"]: x["estado"] for x in res["items"]}
                CASES.append({"nombre": "I1 (CSV + fecha válida) -> OK", "puntos": 25, "ok": by_c.get("I1") == "OK", "detalle": str(by_c)})
                CASES.append({"nombre": "I2 (PDF) y I5 (sin fecha) -> MEJORABLE", "puntos": 25, "ok": by_c.get("I2") == "MEJORABLE" and by_c.get("I5") == "MEJORABLE", "detalle": str(by_c)})
                CASES.append({"nombre": "I3 (contenido=0) y I4 (fecha futura) -> INCIDENCIA", "puntos": 25, "ok": by_c.get("I3") == "INCIDENCIA" and by_c.get("I4") == "INCIDENCIA", "detalle": str(by_c)})
                CASES.append({"nombre": "Resumen agregado exacto (1 OK, 2 MEJORABLE, 2 INCIDENCIA)", "puntos": 25, "ok": res.get("resumen") == {"OK": 1, "MEJORABLE": 2, "INCIDENCIA": 2}, "detalle": str(res.get("resumen"))})
        ''')
    raise ValueError(f"Ejercicio desconocido: {problem_id}")


def evaluate_submission(problem_id: int, user_code: str) -> dict[str, Any]:
    """Ejecuta el código enviado frente al harness del ejercicio en un subproceso aislado."""
    harness = _harness_for(problem_id)
    runner = (
        "import json, sys, time, traceback\n"
        "t0 = time.perf_counter()\n"
        "try:\n"
        + textwrap.indent(user_code, "    ")
        + "\n"
        + textwrap.indent(harness, "    ")
        + "\n    run()\n"
        + "    ms = round((time.perf_counter() - t0) * 1000, 1)\n"
        + "    score = sum(c['puntos'] for c in CASES if c['ok'])\n"
        + "    total = sum(c['puntos'] for c in CASES)\n"
        + "    print(json.dumps({'ok': True, 'score': score, 'max_score': total, 'ms': ms, 'cases': CASES}, ensure_ascii=False))\n"
        + "except Exception:\n"
        + "    ms = round((time.perf_counter() - t0) * 1000, 1)\n"
        + "    print(json.dumps({'ok': False, 'score': 0, 'max_score': 100, 'ms': ms, 'error': traceback.format_exc(), 'cases': []}, ensure_ascii=False))\n"
    )

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(runner)
        tmp_path = tmp.name

    try:
        proc = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True,
            text=True,
            timeout=15,
            encoding="utf-8",
            errors="replace",
        )
        raw = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""
        if not raw:
            return {
                "ok": False,
                "score": 0,
                "max_score": 100,
                "ms": 0,
                "error": proc.stderr or "El código no produjo salida válida.",
                "cases": [],
            }
        return json.loads(raw)
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "score": 0,
            "max_score": 100,
            "ms": 15000,
            "error": "Tiempo límite excedido (Timeout > 15 s). Revisa bucles infinitos o timeouts.",
            "cases": [],
        }
    except Exception as exc:
        return {
            "ok": False,
            "score": 0,
            "max_score": 100,
            "ms": 0,
            "error": f"Error ejecutando evaluación: {exc}",
            "cases": [],
        }
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
