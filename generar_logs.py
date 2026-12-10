"""Genera un CSV ficticio de logins (datos sintéticos, sin personas reales)."""
import csv, random
from datetime import datetime, timedelta

random.seed(42)
USUARIOS = ["ana", "bruno", "carla", "diogo", "eva", "admin"]
inicio = datetime(2026, 12, 7, 9, 0, 0)
filas = []

# Tráfico normal: logins mayoritariamente correctos, algún fallo suelto
for i in range(300):
    t = inicio + timedelta(seconds=random.randint(0, 6 * 3600))
    u = random.choice(USUARIOS)
    ok = random.random() > 0.08
    filas.append((t, u, f"192.168.1.{random.randint(2, 40)}", "OK" if ok else "FAIL"))

# Ataque 1: fuerza bruta rápida contra 'admin' (40 fallos en ~2 min)
t0 = inicio + timedelta(hours=2)
for i in range(40):
    filas.append((t0 + timedelta(seconds=i * 3), "admin", "203.0.113.50", "FAIL"))

# Ataque 2: ataque lento contra 'carla' (1 fallo cada 90 s, 12 fallos)
t0 = inicio + timedelta(hours=4)
for i in range(12):
    filas.append((t0 + timedelta(seconds=i * 90), "carla", "198.51.100.7", "FAIL"))

filas.sort()
with open("logins.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["timestamp", "usuario", "ip", "resultado"])
    for t, u, ip, r in filas:
        w.writerow([t.isoformat(), u, ip, r])
print(f"logins.csv generado con {len(filas)} eventos")
