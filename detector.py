"""Detector de fuerza bruta: compara dos estrategias y genera un panel HTML."""
import csv, html
from collections import defaultdict, deque
from datetime import datetime, timedelta

N = 5                                   # fallos para marcar la cuenta
VENTANA = timedelta(minutes=2)          # ventana deslizante
BLOQUEO = timedelta(minutes=2)          # tiempo de espera tras detección

def leer(ruta):
    with open(ruta, newline="") as f:
        for fila in csv.DictReader(f):
            fila["timestamp"] = datetime.fromisoformat(fila["timestamp"])
            yield fila

def detectar_contador(eventos, n=N):
    """Estrategia A: N fallos consecutivos (se reinicia con un login OK)."""
    seguidos, marcadas = defaultdict(int), {}
    for e in eventos:
        u = e["usuario"]
        if e["resultado"] == "FAIL":
            seguidos[u] += 1
            if seguidos[u] >= n and u not in marcadas:
                marcadas[u] = (e["timestamp"], e["ip"])
        else:
            seguidos[u] = 0
    return marcadas

def detectar_ventana(eventos, n=N, ventana=VENTANA):
    """Estrategia B: N fallos dentro de una ventana deslizante de tiempo."""
    recientes, marcadas = defaultdict(deque), {}
    for e in eventos:
        if e["resultado"] != "FAIL":
            continue
        u, t = e["usuario"], e["timestamp"]
        q = recientes[u]
        q.append(t)
        while q and t - q[0] > ventana:
            q.popleft()
        if len(q) >= n and u not in marcadas:
            marcadas[u] = (t, e["ip"])
    return marcadas

def registrar_solucion(marcadas, ruta="acciones.log"):
    with open(ruta, "w") as f:
        for u, (t, ip) in marcadas.items():
            hasta = t + BLOQUEO
            f.write(f"{t.isoformat()} BLOQUEO usuario={u} ip={ip} hasta={hasta.isoformat()}\n")

def panel_html(a, b, total, ruta="panel.html"):
    usuarios = sorted(set(a) | set(b))
    filas = "".join(
        f"<tr><td>{html.escape(u)}</td><td>{'🚩' if u in a else '—'}</td>"
        f"<td>{'🚩' if u in b else '—'}</td>"
        f"<td>{html.escape((b.get(u) or a.get(u))[1])}</td></tr>" for u in usuarios)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(f"""<!doctype html><meta charset="utf-8"><title>Detector</title>
<style>body{{font-family:sans-serif;max-width:700px;margin:2rem auto}}
td,th{{border:1px solid #ccc;padding:6px 12px}}table{{border-collapse:collapse}}</style>
<h1>Detector de fuerza bruta</h1>
<p>{total} eventos analizados · umbral N={N} · ventana {int(VENTANA.total_seconds())}s</p>
<table><tr><th>Cuenta</th><th>A: contador</th><th>B: ventana</th><th>IP origen</th></tr>{filas}</table>
<p><small>Acciones registradas en acciones.log</small></p>""")

if __name__ == "__main__":
    eventos = list(leer("logins.csv"))
    a, b = detectar_contador(eventos), detectar_ventana(eventos)
    registrar_solucion(b)
    panel_html(a, b, len(eventos))
    print("A (contador):", sorted(a))
    print("B (ventana): ", sorted(b))
