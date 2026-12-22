"""
Servidor web local (Intranet Juez estilo LeetCode) para practicar
los 8 ejercicios de programación de la beca en el Comisionado de Transparencia.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from judge import PROBLEMS, evaluate_submission

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "progreso_juez.json")
PORT = int(os.environ.get("INTRANET_PORT", "8765"))


def load_progress() -> dict:
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"scores": {}, "codes": {}}


def save_progress(data: dict) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class JudgeHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, status: int, payload: dict | list):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            html_path = os.path.join(BASE_DIR, "index.html")
            with open(html_path, "rb") as f:
                raw = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if parsed.path.startswith("/static/"):
            fname = os.path.basename(parsed.path)
            fpath = os.path.join(BASE_DIR, "static", fname)
            if os.path.isfile(fpath):
                ctype = "text/css; charset=utf-8" if fname.endswith(".css") else "application/javascript; charset=utf-8"
                with open(fpath, "rb") as f:
                    raw = f.read()
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

        if parsed.path == "/api/problems":
            prog = load_progress()
            safe_problems = [
                {k: v for k, v in p.items() if k != "solucion"}
                for p in PROBLEMS
            ]
            self._send_json(200, {"problems": safe_problems, "progress": prog})
            return

        if parsed.path.startswith("/api/solution/"):
            try:
                pid = int(parsed.path.rsplit("/", 1)[-1])
                prob = next(p for p in PROBLEMS if p["id"] == pid)
                self._send_json(200, {"id": pid, "solucion": prob["solucion"]})
            except Exception:
                self._send_json(404, {"error": "Ejercicio no encontrado"})
            return

        self._send_json(404, {"error": "Ruta no encontrada"})

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/evaluate":
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                pid = int(body["problem_id"])
                code = str(body["code"])
            except Exception as exc:
                self._send_json(400, {"error": f"Payload inválido: {exc}"})
                return

            result = evaluate_submission(pid, code)
            prog = load_progress()
            prev = prog["scores"].get(str(pid), 0)
            prog["scores"][str(pid)] = max(prev, result.get("score", 0))
            prog["codes"][str(pid)] = code
            save_progress(prog)

            result["best_score"] = prog["scores"][str(pid)]
            result["total_score"] = sum(prog["scores"].values())
            self._send_json(200, result)
            return

        if parsed.path == "/api/run":
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                code = str(body.get("code", ""))
                snippet = str(body.get("snippet", ""))
            except Exception as exc:
                self._send_json(400, {"error": f"Payload inválido: {exc}"})
                return

            full_code = code if not snippet.strip() else f"{code}\n\n{snippet}\n"
            t0 = time.perf_counter()
            try:
                proc = subprocess.run(
                    [sys.executable, "-c", full_code],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                ms = round((time.perf_counter() - t0) * 1000, 1)
                self._send_json(200, {
                    "ok": proc.returncode == 0,
                    "stdout": proc.stdout,
                    "stderr": proc.stderr,
                    "ms": ms,
                })
            except subprocess.TimeoutExpired:
                self._send_json(200, {
                    "ok": False,
                    "stdout": "",
                    "stderr": "Tiempo límite excedido (5 s). Revisa si hay un bucle infinito.",
                    "ms": 5000,
                })
            return

        if parsed.path == "/api/reset":
            save_progress({"scores": {}, "codes": {}})
            self._send_json(200, {"ok": True})
            return

        self._send_json(404, {"error": "Ruta no encontrada"})


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), JudgeHandler)
    print(f"Intranet Juez activa en http://127.0.0.1:{PORT} (Ctrl+C para salir)", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
