# Detector de ataques de fuerza bruta para el Proyecto M2

**Problema:** las cuentas de servidores pequeños reciben muchos intentos de inicio de sesión fallidos y nadie se da cuenta.
**Prototipo:** lee `logins.csv` (datos ficticios), marca cuentas sospechosas con una de las dos estrategias, muestra el resultado en un panel web `panel.py` y registra la acción (bloqueo temporal de 2 min) en `acciones.log`.

## Requisitos e instalación
Python 3.10+. El prototipo solo usa la biblioteca estándar; `pytest` es solo para las pruebas.
Descarga la carpeta, abre una terminal dentro de ella y ejecuta:
  `pip install pytest`

## Repetir proceso de ejecución
    python3 generar_logs.py        # crea logins.csv 
    python3 detector.py            # estrategia B o añadir --estrategia A
    python3 evaluar.py             # compara estrategias (aciertos y falsos positivos)
    python3 -m pytest -v           # 10 pruebas
    python3 panel.py               # panel en http://127.0.0.1:8000

En el panel se puede cambiar la estrategia (A/B), N y la ventana en segundos.

## Decisión técnica (en evaluación)
| Estrategia | Detecta ataque rápido (admin) | Detecta ataque lento (carla) |
|------------|-------------------------------|------------------------------|
| N fallos seguidos | Sí                     | Sí                           |
| ventana (5 fallos / 2 min)   | Sí          | **No**                       |

Conclusión provisional: la ventana deslizante evita bloquear a usuarios legítimos
que fallan a lo largo del día, pero deja pasar ataques lentos. Falta probar una
ventana mayor (p. ej., 15 min) o combinar A+B.

## Por hacer
- [ ] Medir falsos positivos de A y B con los 300 eventos normales
- [ ] Pruebas automáticas (pytest) para los dos detectores
- [ ] Parametrizar N y la ventana por línea de comandos
