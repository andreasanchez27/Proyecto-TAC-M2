"""Panel web (solo biblioteca estándar): http://127.0.0.1:8000/?estrategia=B&n=5&ventana=120"""
import html, sys
from datetime import timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import detector

CSV = "logins.csv"


def parametros(query):
    """Valida los parámetros de la URL; los valores inválidos vuelven al valor por defecto."""
    q = parse_qs(query)

    def entero(nombre, defecto, minimo, maximo):
        try:
            v = int(q.get(nombre, [defecto])[0])
        except ValueError:
            return defecto
        return min(max(v, minimo), maximo)

    estrategia = q.get("estrategia", ["B"])[0]
    if estrategia not in ("A", "B"):
        estrategia = "B"
    return entero("n", 5, 1, 1000), entero("ventana", 120, 1, 86400), estrategia


def render(eventos, descartados, marcadas, n, ventana, estrategia):
    filas = "".join(
        f"<tr><td>{html.escape(u)}</td><td>{html.escape(ip)}</td>"
        f"<td>{t:%H:%M:%S}</td><td>bloqueo {int(detector.BLOQUEO.total_seconds())} s</td></tr>"
        for u, (t, ip) in sorted(marcadas.items())
    ) or "<tr><td colspan=4>Ninguna cuenta sospechosa</td></tr>"
    sel = lambda v: "selected" if v == estrategia else ""
    return f"""<!doctype html><meta charset="utf-8"><title>Detector de fuerza bruta</title>
<style>body{{font-family:sans-serif;max-width:760px;margin:2rem auto}}
td,th{{border:1px solid #ccc;padding:6px 12px}}table{{border-collapse:collapse}}</style>
<h1>Detector de fuerza bruta</h1>
<form>Estrategia <select name="estrategia"><option value="A" {sel("A")}>A: N fallos seguidos</option>
<option value="B" {sel("B")}>B: ventana deslizante</option></select>
N <input name="n" value="{n}" size="3"> Ventana (s) <input name="ventana" value="{ventana}" size="5">
<button>Analizar</button></form>
<p>{len(eventos)} eventos analizados · {descartados} filas descartadas</p>
<table><tr><th>Cuenta</th><th>IP origen</th><th>Detectada a las</th><th>Acción registrada</th></tr>{filas}</table>
<p><small>Acciones escritas en acciones.log</small></p>"""


class Panel(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path != "/":
            self.send_error(404)
            return
        n, ventana, estrategia = parametros(url.query)
        try:
            eventos, desc = detector.leer(CSV)
        except (FileNotFoundError, ValueError) as err:
            self.send_error(500, f"No se pudo leer {CSV}: {err}")
            return
        marcadas = detector.detectar(eventos, estrategia, n, timedelta(seconds=ventana))
        detector.registrar_solucion(marcadas)
        cuerpo = render(eventos, desc, marcadas, n, ventana, estrategia).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)


if __name__ == "__main__":
    puerto = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Panel en http://127.0.0.1:{puerto}  (Ctrl+C para salir)")
    HTTPServer(("127.0.0.1", puerto), Panel).serve_forever()
