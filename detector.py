"""Detector de fuerza bruta: lectura de logs, dos estrategias y registro de acciones."""
import csv
from collections import defaultdict, deque, Counter
from datetime import datetime, timedelta

N_DEFECTO = 5
VENTANA_DEFECTO = timedelta(minutes=15)   # decidida con evaluar.py (ver README)
BLOQUEO = timedelta(minutes=5)            # OWASP WSTG: 5-30 min es un compromiso razonable
COLUMNAS = {"timestamp", "usuario", "ip", "resultado"}


def leer(ruta):
    """Lee el CSV. Devuelve (eventos ordenados, nº de filas descartadas).

    Las filas mal formadas se descartan y se cuentan (no tumban el análisis).
    Si faltan columnas obligatorias lanza ValueError.
    """
    eventos, descartados = [], 0
    with open(ruta, newline="") as f:
        lector = csv.DictReader(f)
        if not COLUMNAS <= set(lector.fieldnames or []):
            raise ValueError(f"El CSV necesita las columnas {sorted(COLUMNAS)}")
        for fila in lector:
            try:
                fila["timestamp"] = datetime.fromisoformat(fila["timestamp"])
                if fila["resultado"] not in ("OK", "FAIL") or not fila["usuario"]:
                    raise ValueError
            except (ValueError, TypeError):
                descartados += 1
                continue
            eventos.append(fila)
    eventos.sort(key=lambda e: e["timestamp"])
    return eventos, descartados

def _ip_principal(ips):
    """IP que más fallos acumula entre los contados (la del probable atacante)."""
    return Counter(ips).most_common(1)[0][0]
    

def detectar_contador(eventos, n=N_DEFECTO):
    """Estrategia A: N fallos seguidos; un login correcto reinicia el contador."""
    seguidos, marcadas = defaultdict(int), {}
    for e in eventos:
        u = e["usuario"]
        if e["resultado"] == "FAIL":
            seguidos[u].append(e["ip])
            if len(seguidos[u]) >= n and u not in marcadas:
                marcadas[u] = (e["timestamp"], _ip_principal(seguidos[u]))
        else:
            seguidos[u] = []
    return marcadas


def detectar_ventana(eventos, n=N_DEFECTO, ventana=VENTANA_DEFECTO):
    """Estrategia B: N fallos dentro de una ventana deslizante (límite inclusivo)."""
    recientes, marcadas = defaultdict(deque), {}
    for e in eventos:
        if e["resultado"] != "FAIL":
            continue
        u, t = e["usuario"], e["timestamp"]
        q = recientes[u]
        q.append((t, e["ip"]))
        while q and t - q[0][0] > ventana:
            q.popleft()
        if len(q) >= n and u not in marcadas:
            marcadas[u] = (t, _ip_principal(ip for _, ip in q))
    return marcadas


def detectar(eventos, estrategia="B", n=N_DEFECTO, ventana=VENTANA_DEFECTO):
    if estrategia == "A":
        return detectar_contador(eventos, n)
    return detectar_ventana(eventos, n, ventana)


def registrar_solucion(marcadas, ruta="acciones.log"):
    """Registra el bloqueo temporal de cada cuenta marcada (refleja la última ejecución)."""
    with open(ruta, "w") as f:
        for u, (t, ip) in marcadas.items():
            f.write(f"{t.isoformat()} BLOQUEO usuario={u} ip={ip} "
                    f"hasta={(t + BLOQUEO).isoformat()}\n")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Detector de fuerza bruta")
    p.add_argument("csv", nargs="?", default="logins.csv")
    p.add_argument("-n", type=int, default=N_DEFECTO)
    p.add_argument("--ventana", type=int, default=int(VENTANA_DEFECTO.total_seconds()),
                   help="segundos (solo estrategia B)")
    p.add_argument("--estrategia", choices=["A", "B"], default="B")
    a = p.parse_args()
    eventos, desc = leer(a.csv)
    marcadas = detectar(eventos, a.estrategia, a.n, timedelta(seconds=a.ventana))
    registrar_solucion(marcadas)
    print(f"{len(eventos)} eventos ({desc} filas descartadas) · estrategia {a.estrategia}")
    print("Cuentas marcadas:", sorted(marcadas) or "ninguna")
