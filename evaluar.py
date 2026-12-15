"""Compara las estrategias con el CSV sintético (verdad conocida) y mide aciertos y falsos positivos."""
from datetime import timedelta
import detector

ATACANTES = {"admin", "carla"}   # verdad conocida de generar_logs.py

CONFIGS = [
    ("A  contador (N=5)", "A", timedelta(0)),
    ("B  ventana 2 min", "B", timedelta(minutes=2)),
    ("B  ventana 15 min", "B", timedelta(minutes=15)),
]

eventos, _ = detector.leer("logins.csv")
print(f"{'Configuración':20} {'Detectados':>10} {'Perdidos':>9} {'Falsos pos.':>12}")
for nombre, est, vent in CONFIGS:
    m = set(detector.detectar(eventos, est, 5, vent))
    print(f"{nombre:20} {len(m & ATACANTES):>7}/{len(ATACANTES)} "
          f"{len(ATACANTES - m):>9} {len(m - ATACANTES):>12}   marcadas={sorted(m)}")
