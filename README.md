# Intranet Juez · T-Canaria & Transparencia

Entorno web local de entrenamiento técnico estilo **LeetCode** (en Python 3) diseñado para preparar el perfil de **Ingeniería Informática** en el **Comisionado de Transparencia de Canarias**.

Incluye un servidor HTTP propio sin dependencias externas, editor de código con **resaltado de sintaxis Python en tiempo real**, ejecución aislada de pruebas por subproceso, glosario interactivo de términos oficiales y **14 ejercicios prácticos** divididos en 3 niveles.

---

## Características principales

- **Cero dependencias externas:** funciona con la librería estándar de Python 3 (`http.server`, `json`, `subprocess`).
- **Editor con resaltado de sintaxis Python:** palabras clave, funciones, tipos/builtins, cadenas, comentarios, números y decoradores, además de soporte para `Tab` y atajo `Ctrl+Enter`.
- **Juez automático con casos reales y límite:** evalúa cada envío en un subproceso aislado (timeout de 15 s) y devuelve puntuación (`0–100`), tiempo de ejecución y detalle por cada caso de prueba.
- **Persistencia local:** guarda automáticamente tu mejor puntuación y el último código de cada ejercicio en `progreso_juez.json`.
- **Glosario interactivo integrado:** diccionario rápido con buscador para dominar conceptos clave (`ICIO`, `ICS`, `ICPA`, `ITV`, `ITCanarias`, `T-Canaria`, `CKAN`, `DCAT-AP`, `API REST apientidades/v1`, `JWT`, `RFC 7807`, `WAF`, `Cl@ve`, etc.).

---

## Catálogo de ejercicios (14 retos · 1.400 pts)

### Nivel 0 · Calentamiento Python (6 ejercicios)
| ID | Ejercicio | Conceptos |
| :---: | :--- | :--- |
| `0.1` | Hola ITCanarias | Variables, operaciones básicas y `min` |
| `0.2` | Una obligación | Diccionarios y condicionales `if/else` |
| `0.3` | Contar semáforos | Bucles `for` y conteo |
| `0.4` | Filtrar entidades obligadas | `for + if` y umbrales de la Ley 12/2014 |
| `0.5` | Limpiar URL y comprobar fecha | Manejo de cadenas (`str`) y fechas (`date`) |
| `0.6` | Dividir en lotes | *Slicing* y `range` (preparación para *chunking*) |

### Nivel 1 · Fundamentos T-Canaria (4 ejercicios)
| ID | Ejercicio | Módulo |
| :---: | :--- | :--- |
| `1` | Motor de cálculo ITCanarias y top-3 peores | Metodología ITCanarias |
| `5` | Auditor HTML: fechas futuras, buscador y accesibilidad | Soporte Web (`ICS`) |
| `6` | Analítica CKAN: caídas ocultas por efecto techo | CKAN & Power BI |
| `7` | Validador de metadatos DCAT-AP / CKAN | Datos Abiertos |

### Nivel 2 · Retos Avanzados (4 ejercicios)
| ID | Ejercicio | Módulo |
| :---: | :--- | :--- |
| `2` | Verificador asíncrono de URLs (semáforo T-Canaria) | Comprobador HTTP |
| `3` | Clasificador Open Data por bytes mágicos | Reutilización (20 %) |
| `4` | Cliente REST `apientidades/v1` (`JWT`, `RFC 7807`, *Chunking*) | API REST T-Canaria |
| `8` | Pipeline integrador de pre-auditoría de portal | Integración E2E |

---

## Estructura del proyecto

```text
intranet_juez/
├── server.py             # Servidor HTTP local (puerto 8765) y API REST (/api/problems, /api/evaluate, /api/solution, /api/reset)
├── index.html            # Interfaz web completa (editor con syntax highlighting, glosario y visor de resultados)
├── judge.py              # Banco de ejercicios principales, casos de prueba y motor de evaluación aislada
├── warmup_problems.py    # Ejercicios de Nivel 0 (Calentamiento Python)
├── iniciar_intranet.bat  # Lanzador rápido en Windows
└── README.md             # Documentación del proyecto
```

---

## Requisitos e inicio rápido

### Requisitos
- **Python 3.10+** (recomendado Python 3.12).
- Navegador web moderno (Chrome, Edge, Firefox).

### Arrancar en Windows
Haz doble clic en `iniciar_intranet.bat` o ejecuta en una terminal:

```powershell
python server.py
```

Después abre en tu navegador:
```text
http://127.0.0.1:8765
```

> Puedes cambiar el puerto definiendo la variable de entorno `INTRANET_PORT` (por defecto `8765`).

---

## API interna del servidor

| Método | Ruta | Descripción |
| :---: | :--- | :--- |
| `GET` | `/` | Sirve la interfaz web (`index.html`). |
| `GET` | `/api/problems` | Devuelve los enunciados (sin soluciones) y el progreso guardado. |
| `GET` | `/api/solution/<id>` | Devuelve la solución de referencia del ejercicio `<id>`. |
| `POST` | `/api/evaluate` | Evalúa `{ "problem_id": <id>, "code": "<python>" }` y actualiza el progreso. |
| `POST` | `/api/reset` | Reinicia las puntuaciones y el código guardado. |
