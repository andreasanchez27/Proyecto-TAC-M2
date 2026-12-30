"""Genera un CSV ficticio de logins (datos sintéticos, sin personas reales).

Escenarios incluidos:
  - tráfico normal (300 eventos, ~8 % de fallos sueltos)
  - admin   : ataque rápido (40 fallos en ~2 min)           -> debe detectarse
  - carla   : ataque lento (1 fallo cada 90 s, 12 fallos)   -> debe detectarse
  - nuria   : 4 fallos en 40 s y luego acierta (caso límite) -> NO debe marcarse
  - servicio: cuenta de servicio con token caducado, 6 fallos
              espaciados 1 h sin ningún acierto             -> NO debe marcarse
"""
import csv, random, argparse
from datetime import datetime, timedelta

USUARIOS = ["ana", "bruno", "carla", "diogo", "eva", "admin"]
ATACANTES = {"admin", "carla"}          # verdad conocida (la usa evaluar.py)


def generar(semilla=42):
    """Devuelve la lista ordenada de eventos (timestamp, usuario, ip, resultado)."""
    rnd = random.Random(semilla)
    inicio = datetime(2026, 12, 7, 9, 0, 0)
    filas = []

    for _ in range(300):
        t = inicio + timedelta(seconds=rnd.randint(0, 6 * 3600))
        u = rnd.choice(USUARIOS)
        ok = rnd.random() > 0.08
        filas.append((t, u, f"192.168.1.{rnd.randint(2, 40)}", "OK" if ok else "FAIL"))

    t0 = inicio + timedelta(hours=2)
    for i in range(40):
        filas.append((t0 + timedelta(seconds=i * 3), "admin", "203.0.113.50", "FAIL"))

    t0 = inicio + timedelta(hours=4)
    for i in range(12):
        filas.append((t0 + timedelta(seconds=i * 90), "carla", "198.51.100.7", "FAIL"))

    t0 = inicio + timedelta(hours=1)
    for i in range(4):
        filas.append((t0 + timedelta(seconds=i * 10), "nuria", "192.168.1.99", "FAIL"))
    filas.append((t0 + timedelta(seconds=50), "nuria", "192.168.1.99", "OK"))

    t0 = inicio + timedelta(minutes=30)
    for i in range(6):
        filas.append((t0 + timedelta(hours=i), "servicio", "10.0.0.5", "FAIL"))

    filas.sort()
    return filas

def escribir(filas, ruta="logins.csv"):
    with open(ruta, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "usuario", "ip", "resultado"])
        for t, u, ip, r in filas:
            w.writerow([t.isoformat(), u, ip, r])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Genera logins.csv sintético")
    p.add_argument("--semilla", type=int, default=42)
    p.add_argument("--salida", default="logins.csv")
    a = p.parse_args()
    filas = generar(a.semilla)
    escribir(filas, a.salida)
    print(f"{a.salida} generado con {len(filas)} eventos (semilla {a.semilla})")

