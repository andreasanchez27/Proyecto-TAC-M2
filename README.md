# Detector de ataques de fuerza bruta para el Proyecto M2

**Problema:** las cuentas de servidores pequeños reciben muchos intentos de inicio de sesión fallidos y nadie se da cuenta.
**Prototipo:** lee `logins.csv` (datos ficticios), marca cuentas sospechosas, genera `panel.html` y registra la acción en `acciones.log`.

## Uso
    python3 generar_logs.py   # crea logins.csv sintético
    python3 detector.py       # genera panel.html y acciones.log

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
