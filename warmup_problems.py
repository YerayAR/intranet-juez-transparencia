"""
Ejercicios de Nivel 0 (Calentamiento progresivo en Python)
para retomar la sintaxis desde cero antes de los retos avanzados.
"""

from __future__ import annotations

import textwrap
from typing import Any

WARMUP_PROBLEMS: list[dict[str, Any]] = [
    {
        "id": 101,
        "slug": "warmup-01-variables",
        "nivel": 0,
        "titulo": "0.1 · Hola ITCanarias (variables y min)",
        "dificultad": "Inicio suave",
        "modulo": "Nivel 0 · Calentamiento Python",
        "firma": "def calcular_nota_simple(icio: float, ics: float, itv: float) -> float:",
        "descripcion": (
            "Primer ejercicio para soltar los dedos: recibe tres números decimales "
            "(<code>icio</code>, <code>ics</code>, <code>itv</code> entre 0.0 y 1.0) y devuelve la nota final "
            "del <strong>ITCanarias</strong> redondeada a 2 decimales."
        ),
        "requisitos": [
            "Calcula <code>icpa = (icio * 7.0) + (ics * 3.0)</code>.",
            "Suma <code>itv</code> sin pasar nunca de <code>10.0</code> usando <code>min(10.0, ...)</code>.",
            "Devuelve el resultado redondeado a 2 decimales con <code>round(nota, 2)</code>.",
        ],
        "ejemplo": (
            "calcular_nota_simple(0.8, 0.5, 0.4) -> 7.5\n"
            "calcular_nota_simple(1.0, 1.0, 0.9) -> 10.0"
        ),
        "chuleta": (
            "# Variables, multiplicación, min() y round():\n"
            "x = min(10.0, a + b)\n"
            "return round(x, 2)"
        ),
        "pistas": [
            "No necesitas bucles ni listas: son solo 3 líneas dentro de la función.",
        ],
        "plantilla": textwrap.dedent('''\
            def calcular_nota_simple(icio: float, ics: float, itv: float) -> float:
                # 1) Calcula icpa = (icio * 7.0) + (ics * 3.0)
                # 2) Suma itv y aplica min(10.0, ...)
                # 3) Devuelve round(..., 2)
                pass
        '''),
        "solucion": textwrap.dedent('''\
            def calcular_nota_simple(icio: float, ics: float, itv: float) -> float:
                icpa = (icio * 7.0) + (ics * 3.0)
                total = min(10.0, icpa + itv)
                return round(total, 2)
        '''),
    },
    {
        "id": 102,
        "slug": "warmup-02-dict-if",
        "nivel": 0,
        "titulo": "0.2 · Una obligación (diccionarios e if/else)",
        "dificultad": "Inicio suave",
        "modulo": "Nivel 0 · Calentamiento Python",
        "firma": "def puntuar_una_obligacion(ob: dict) -> float:",
        "descripcion": (
            "Practica el acceso a diccionarios y condicionales <code>if/else</code> con una sola obligación del ICIO. "
            "Recibes <code>ob</code> con las claves <code>contenido</code>, <code>actualizacion</code>, "
            "<code>reutilizacion</code>, <code>forma</code> y <code>accesibilidad</code> (valores de 0 a 100)."
        ),
        "requisitos": [
            "Si <code>ob['contenido'] == 0</code>, devuelve directamente <code>0.0</code>.",
            "Si no, multiplica cada clave por su peso (<code>0.40, 0.30, 0.20, 0.05, 0.05</code>), divide entre <code>100.0</code> y redondea a 4 decimales.",
        ],
        "ejemplo": (
            "puntuar_una_obligacion({'contenido': 0, 'actualizacion': 100, 'reutilizacion': 100, 'forma': 100, 'accesibilidad': 100}) -> 0.0\n"
            "puntuar_una_obligacion({'contenido': 85, 'actualizacion': 100, 'reutilizacion': 50, 'forma': 100, 'accesibilidad': 100}) -> 0.84"
        ),
        "chuleta": (
            "# Acceso a diccionario y salida temprana:\n"
            "if ob['contenido'] == 0:\n"
            "    return 0.0"
        ),
        "pistas": [
            "Empieza por el <code>if ob['contenido'] == 0: return 0.0</code> para evitar calcular de más.",
        ],
        "plantilla": textwrap.dedent('''\
            def puntuar_una_obligacion(ob: dict) -> float:
                # Tu código aquí
                pass
        '''),
        "solucion": textwrap.dedent('''\
            def puntuar_una_obligacion(ob: dict) -> float:
                if ob["contenido"] == 0:
                    return 0.0
                total = (
                    ob["contenido"] * 0.40
                    + ob["actualizacion"] * 0.30
                    + ob["reutilizacion"] * 0.20
                    + ob["forma"] * 0.05
                    + ob["accesibilidad"] * 0.05
                )
                return round(total / 100.0, 4)
        '''),
    },
    {
        "id": 103,
        "slug": "warmup-03-for-contar",
        "nivel": 0,
        "titulo": "0.3 · Contar semáforos (bucle for)",
        "dificultad": "Inicio suave",
        "modulo": "Nivel 0 · Calentamiento Python",
        "firma": "def contar_semaforos(estados: list[str]) -> dict:",
        "descripcion": (
            "Practica bucles <code>for</code> y contadores. Recibes una lista con resultados del comprobador de URLs "
            "(ej. <code>['VERDE', 'ROJO', 'VERDE', 'AMBAR']</code>) y debes devolver cuántas URLs hay de cada color."
        ),
        "requisitos": [
            "Devuelve siempre un diccionario con las tres claves: <code>'VERDE'</code>, <code>'AMBAR'</code> y <code>'ROJO'</code> (aunque alguna valga <code>0</code>).",
            "Si aparece un estado desconocido en la lista, ignóralo sin lanzar error.",
        ],
        "ejemplo": (
            "contar_semaforos(['VERDE', 'VERDE', 'ROJO']) -> {'VERDE': 2, 'AMBAR': 0, 'ROJO': 1}"
        ),
        "chuleta": (
            "# Inicializar contador y recorrer lista:\n"
            "conteo = {'VERDE': 0, 'AMBAR': 0, 'ROJO': 0}\n"
            "for e in estados:\n"
            "    if e in conteo:\n"
            "        conteo[e] += 1"
        ),
        "pistas": [
            "Inicializa el diccionario con los tres colores a <code>0</code> antes del <code>for</code>.",
        ],
        "plantilla": textwrap.dedent('''\
            def contar_semaforos(estados: list[str]) -> dict:
                conteo = {"VERDE": 0, "AMBAR": 0, "ROJO": 0}
                # Recorre estados con un for y suma 1 cuando toque
                return conteo
        '''),
        "solucion": textwrap.dedent('''\
            def contar_semaforos(estados: list[str]) -> dict:
                conteo = {"VERDE": 0, "AMBAR": 0, "ROJO": 0}
                for estado in estados:
                    if estado in conteo:
                        conteo[estado] += 1
                return conteo
        '''),
    },
    {
        "id": 104,
        "slug": "warmup-04-filtrar-entidades",
        "nivel": 0,
        "titulo": "0.4 · Filtrar entidades obligadas (for + if)",
        "dificultad": "Inicio suave",
        "modulo": "Nivel 0 · Calentamiento Python",
        "firma": "def filtrar_obligadas(entidades: list[dict]) -> list[str]:",
        "descripcion": (
            "Practica listas de diccionarios y condiciones compuestas aplicando el art. 3 de la Ley 12/2014. "
            "Cada elemento de <code>entidades</code> tiene <code>nombre</code>, <code>subvencion_cac</code> y <code>ingresos</code>."
        ),
        "requisitos": [
            "Una entidad está obligada si <code>subvencion_cac &gt; 60000</code>, O si <code>subvencion_cac &gt; 5000</code> y representa más del 30 % de sus <code>ingresos</code> (<code>ingresos &gt; 0</code> y <code>subvencion_cac / ingresos &gt; 0.30</code>).",
            "Devuelve una lista solo con los <code>nombre</code> (strings) que cumplan la condición, en el mismo orden.",
        ],
        "ejemplo": (
            "Input: [{'nombre': 'ONG A', 'subvencion_cac': 70000, 'ingresos': 500000}, {'nombre': 'Club B', 'subvencion_cac': 4000, 'ingresos': 10000}]\n"
            "Output: ['ONG A']"
        ),
        "chuleta": (
            "# Construir lista filtrada:\n"
            "resultado = []\n"
            "for ent in entidades:\n"
            "    if condicion:\n"
            "        resultado.append(ent['nombre'])"
        ),
        "pistas": [
            "Comprueba <code>ent['ingresos'] &gt; 0</code> antes de dividir para evitar <code>ZeroDivisionError</code>.",
        ],
        "plantilla": textwrap.dedent('''\
            def filtrar_obligadas(entidades: list[dict]) -> list[str]:
                obligadas = []
                # Recorre entidades y usa .append(ent["nombre"]) si cumple los umbrales
                return obligadas
        '''),
        "solucion": textwrap.dedent('''\
            def filtrar_obligadas(entidades: list[dict]) -> list[str]:
                obligadas = []
                for ent in entidades:
                    sub = ent["subvencion_cac"]
                    ing = ent["ingresos"]
                    por_importe = sub > 60000
                    por_porcentaje = sub > 5000 and ing > 0 and (sub / ing) > 0.30
                    if por_importe or por_porcentaje:
                        obligadas.append(ent["nombre"])
                return obligadas
        '''),
    },
    {
        "id": 105,
        "slug": "warmup-05-strings-fechas",
        "nivel": 0,
        "titulo": "0.5 · Limpiar URL y comprobar fecha (str y date)",
        "dificultad": "Inicio suave",
        "modulo": "Nivel 0 · Calentamiento Python",
        "firma": "def revisar_enlace_y_fecha(url: str, fecha_str: str, hoy_str: str) -> dict:",
        "descripcion": (
            "Practica métodos básicos de cadenas (<code>strip</code>, <code>startswith</code>) y comparación de fechas ISO "
            "con <code>date.fromisoformat()</code> (regla de T-Canaria contra fechas futuras)."
        ),
        "requisitos": [
            "Limpia espacios sobrantes al principio y final de <code>url</code> con <code>.strip()</code>.",
            "<code>es_https</code>: <code>True</code> si la URL limpia empieza por <code>'https://'</code>.",
            "Convierte <code>fecha_str</code> y <code>hoy_str</code> (ambas <code>'YYYY-MM-DD'</code>) con <code>date.fromisoformat()</code> y devuelve <code>es_futura: fecha &gt; hoy</code>.",
            "Devuelve <code>{'url': url_limpia, 'es_https': ..., 'es_futura': ...}</code>.",
        ],
        "ejemplo": (
            "revisar_enlace_y_fecha('  https://ayto.es/pa  ', '2027-02-01', '2026-12-11')\n"
            "-> {'url': 'https://ayto.es/pa', 'es_https': True, 'es_futura': True}"
        ),
        "chuleta": (
            "from datetime import date\n"
            "u = url.strip()\n"
            "f = date.fromisoformat(fecha_str)"
        ),
        "pistas": [
            "<code>date.fromisoformat('2026-12-11')</code> ya viene integrado en Python 3.12 sin usar <code>strptime</code>.",
        ],
        "plantilla": textwrap.dedent('''\
            from datetime import date

            def revisar_enlace_y_fecha(url: str, fecha_str: str, hoy_str: str) -> dict:
                # Tu código aquí
                pass
        '''),
        "solucion": textwrap.dedent('''\
            from datetime import date

            def revisar_enlace_y_fecha(url: str, fecha_str: str, hoy_str: str) -> dict:
                url_limpia = url.strip()
                fecha = date.fromisoformat(fecha_str)
                hoy = date.fromisoformat(hoy_str)
                return {
                    "url": url_limpia,
                    "es_https": url_limpia.startswith("https://"),
                    "es_futura": fecha > hoy,
                }
        '''),
    },
    {
        "id": 106,
        "slug": "warmup-06-trocear-lotes",
        "nivel": 0,
        "titulo": "0.6 · Dividir en lotes (slicing y range)",
        "dificultad": "Inicio suave",
        "modulo": "Nivel 0 · Calentamiento Python",
        "firma": "def trocear_lotes(elementos: list, tam_lote: int) -> list[list]:",
        "descripcion": (
            "Último paso del calentamiento (te prepara directamente para el chunking de 2.000 ítems de la API). "
            "Dada una lista <code>elementos</code> y un entero positivo <code>tam_lote</code>, divídela en sublistas de tamaño máximo <code>tam_lote</code>."
        ),
        "requisitos": [
            "Si <code>elementos</code> está vacía, devuelve <code>[]</code>.",
            "Conserva el orden original de los elementos; el último lote puede tener menos de <code>tam_lote</code> elementos.",
        ],
        "ejemplo": (
            "trocear_lotes([10, 20, 30, 40, 50], 2) -> [[10, 20], [30, 40], [50]]"
        ),
        "chuleta": (
            "# Slicing por pasos con range(inicio, fin, paso):\n"
            "for i in range(0, len(elementos), tam_lote):\n"
            "    lote = elementos[i : i + tam_lote]"
        ),
        "pistas": [
            "El tercer argumento de <code>range(0, len(elementos), tam_lote)</code> avanza de <code>tam_lote</code> en <code>tam_lote</code>.",
        ],
        "plantilla": textwrap.dedent('''\
            def trocear_lotes(elementos: list, tam_lote: int) -> list[list]:
                # Tu código aquí
                pass
        '''),
        "solucion": textwrap.dedent('''\
            def trocear_lotes(elementos: list, tam_lote: int) -> list[list]:
                lotes = []
                for i in range(0, len(elementos), tam_lote):
                    lotes.append(elementos[i : i + tam_lote])
                return lotes
        '''),
    },
]


def warmup_harness(problem_id: int) -> str | None:
    if problem_id == 101:
        return textwrap.dedent('''\
            CASES = []
            def run():
                r1 = calcular_nota_simple(0.8, 0.5, 0.4)
                CASES.append({"nombre": "Caso estándar (0.8, 0.5, 0.4) -> 7.5", "puntos": 40, "ok": r1 == 7.5, "detalle": f"Obtenido={r1}"})
                r2 = calcular_nota_simple(1.0, 1.0, 0.9)
                CASES.append({"nombre": "Tope máximo en 10.0", "puntos": 30, "ok": r2 == 10.0, "detalle": f"Obtenido={r2}"})
                r3 = calcular_nota_simple(0.842, 0.625, 0.0)
                CASES.append({"nombre": "Redondeo a 2 decimales (7.77)", "puntos": 30, "ok": r3 == 7.77, "detalle": f"Obtenido={r3}"})
        ''')
    if problem_id == 102:
        return textwrap.dedent('''\
            CASES = []
            def run():
                r1 = puntuar_una_obligacion({"contenido": 0, "actualizacion": 100, "reutilizacion": 100, "forma": 100, "accesibilidad": 100})
                CASES.append({"nombre": "Regla bloqueante contenido == 0 -> 0.0", "puntos": 40, "ok": r1 == 0.0, "detalle": f"Obtenido={r1}"})
                r2 = puntuar_una_obligacion({"contenido": 85, "actualizacion": 100, "reutilizacion": 50, "forma": 100, "accesibilidad": 100})
                CASES.append({"nombre": "Cálculo ponderado -> 0.84", "puntos": 30, "ok": r2 == 0.84, "detalle": f"Obtenido={r2}"})
                r3 = puntuar_una_obligacion({"contenido": 100, "actualizacion": 100, "reutilizacion": 100, "forma": 100, "accesibilidad": 100})
                CASES.append({"nombre": "Todo al 100 -> 1.0", "puntos": 30, "ok": r3 == 1.0, "detalle": f"Obtenido={r3}"})
        ''')
    if problem_id == 103:
        return textwrap.dedent('''\
            CASES = []
            def run():
                r1 = contar_semaforos(["VERDE", "ROJO", "VERDE", "AMBAR"])
                CASES.append({"nombre": "Conteo mixto correcto", "puntos": 40, "ok": r1 == {"VERDE": 2, "AMBAR": 1, "ROJO": 1}, "detalle": str(r1)})
                r2 = contar_semaforos([])
                CASES.append({"nombre": "Lista vacía devuelve los 3 colores en 0", "puntos": 30, "ok": r2 == {"VERDE": 0, "AMBAR": 0, "ROJO": 0}, "detalle": str(r2)})
                r3 = contar_semaforos(["VERDE", "OTRO", "ROJO"])
                CASES.append({"nombre": "Ignora estados desconocidos sin fallar", "puntos": 30, "ok": r3 == {"VERDE": 1, "AMBAR": 0, "ROJO": 1}, "detalle": str(r3)})
        ''')
    if problem_id == 104:
        return textwrap.dedent('''\
            CASES = []
            def run():
                ents = [
                    {"nombre": "A_65k", "subvencion_cac": 65000, "ingresos": 500000},
                    {"nombre": "B_45k_32pct", "subvencion_cac": 45000, "ingresos": 140000},
                    {"nombre": "C_4k_80pct", "subvencion_cac": 4000, "ingresos": 5000},
                    {"nombre": "D_cero_ing", "subvencion_cac": 10000, "ingresos": 0},
                    {"nombre": "E_no_llega", "subvencion_cac": 20000, "ingresos": 100000},
                ]
                r = filtrar_obligadas(ents)
                CASES.append({"nombre": "Detecta >60.000 € (A_65k) y >5.000 € + >30 % (B_45k_32pct)", "puntos": 50, "ok": "A_65k" in r and "B_45k_32pct" in r, "detalle": str(r)})
                CASES.append({"nombre": "Descarta <5.000 € (C), ingresos=0 sin dividir por cero (D) y <30 % (E)", "puntos": 50, "ok": r == ["A_65k", "B_45k_32pct"], "detalle": str(r)})
        ''')
    if problem_id == 105:
        return textwrap.dedent('''\
            CASES = []
            def run():
                r1 = revisar_enlace_y_fecha("  https://ayto.es/pa  ", "2027-02-01", "2026-12-11")
                CASES.append({"nombre": "Limpia espacios, HTTPS=True y detecta fecha futura", "puntos": 50, "ok": r1 == {"url": "https://ayto.es/pa", "es_https": True, "es_futura": True}, "detalle": str(r1)})
                r2 = revisar_enlace_y_fecha("http://insegura.es", "2026-12-11", "2026-12-11")
                CASES.append({"nombre": "HTTP=False y fecha igual a hoy no es futura", "puntos": 50, "ok": r2 == {"url": "http://insegura.es", "es_https": False, "es_futura": False}, "detalle": str(r2)})
        ''')
    if problem_id == 106:
        return textwrap.dedent('''\
            CASES = []
            def run():
                r1 = trocear_lotes([10, 20, 30, 40, 50], 2)
                CASES.append({"nombre": "Trocea 5 elementos en lotes de 2 -> [[10,20],[30,40],[50]]", "puntos": 40, "ok": r1 == [[10, 20], [30, 40], [50]], "detalle": str(r1)})
                r2 = trocear_lotes([], 3)
                CASES.append({"nombre": "Lista vacía -> []", "puntos": 30, "ok": r2 == [], "detalle": str(r2)})
                r3 = trocear_lotes(list(range(4500)), 2000)
                CASES.append({"nombre": "Simula 4.500 celdas en lotes de 2.000", "puntos": 30, "ok": [len(x) for x in r3] == [2000, 2000, 500], "detalle": str([len(x) for x in r3])})
        ''')
    return None
