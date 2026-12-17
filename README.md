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
| Configuración | Ataques detectados | Falsos positivos |
|---|---|---|
| A: 5 fallos seguidos | 2/2 | 1 (cuenta de servicio con 6 fallos espaciados 1 h) |
| B: ventana de 2 min | 1/2 (pierde el ataque lento) | 0 |
| B: ventana de 15 min | 2/2 | 0 |

Conclusión provisoria: la ventana deslizante es más precisa, pero el tamaño de la
ventana importa. Falta comprobarlo con más datos antes de cerrar la decisión.

Resultados con los datos sintéticos (`evaluacion.txt`)

## Pruebas
`test_detector.py`: casos normales, límite (N-1 fallos, ventana exacta de 120 s, login correcto que reinicia el contador) y fallos (CSV con filas mal formadas, CSV sin columnas, parámetros inválidos del panel).

## Limitaciones conocidas / pendiente
- La estrategia A se retrasa si el dueño legítimo acierta durante el ataque (reinicia el contador).
- La IP mostrada es la del evento que dispara la detección, no necesariamente la del atacante.
- Datos solo sintéticos; el bloqueo se registra pero no se aplica a ningún sistema real.
- Pendiente: nota técnica en LaTeX (`relatorio/`), comparación con soluciones existentes.
