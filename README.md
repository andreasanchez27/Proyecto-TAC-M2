# Detector de ataques de fuerza bruta para el Proyecto M2

**Problema:** en servidores pequeños nadie revisa los registros y una cuenta puede recibir
cientos de intentos de acceso fallidos sin que el administrador se entere.
**Prototipo:** lee un CSV de logins (datos ficticios), marca las cuentas sospechosas con una de
dos estrategias, las muestra en un panel web y registra la acción (bloqueo temporal de
5 min) en `acciones.log`. El bloqueo se **registra**, no se aplica a ningún sistema real.

## Requisitos e instalación
Python 3.10 o superior. El prototipo solo usa la biblioteca estándar; `pytest` es solo para las pruebas.
Descarga la carpeta, abre una terminal dentro de ella y ejecuta:
  `pip install pytest`

## Repetir la demostración en orden
    python3 generar_logs.py        # crea logins.csv (363 eventos sintéticos, semilla 42)
    python3 detector.py            # análisis por línea de comandos (estrategia B, 15 min)
    python3 detector.py --estrategia A
    python3 panel.py               # panel en http://127.0.0.1:8000
    python3 evaluar.py             # compara las estrategias (aciertos y falsos positivos)
    python3 -m pytest -v           # 16 pruebas

En el panel se cambian la estrategia (A/B), N y la ventana (segundos) y se pulsa «Analizar».
Cada análisis reescribe `acciones.log`. Resultado esperado con los datos de ejemplo
(estrategia B, N=5, 900 s): se marcan `admin` y `carla`.

## Estructura
| Ruta | Contenido |
|---|---|
| `generar_logs.py` | Generador de datos sintéticos (tráfico normal + 4 escenarios) |
| `detector.py` | Lectura/validación, estrategias A y B, registro de acciones |
| `panel.py` | Panel web (HTTP, biblioteca estándar) |
| `evaluar.py` | Aciertos y falsos positivos de cada configuración |
| `tests/test_detector.py` | 16 pruebas (normal, límite, fallo, recuperación) |
| `evidencias/` | Salidas guardadas: pytest, evaluación, demo, mutaciones, fallo sin CSV |
| `docs/` | Diagrama de arquitectura (`.dot`, `.png`, `.pdf`) |
| `relatorio/` | Nota técnica en LaTeX (`main-es.tex`) y PDF compilado |

## Decisión técnica
¿Cómo decidir que una cuenta está bajo ataque? A: N fallos seguidos. B: N fallos en una
ventana deslizante. Resultado con 20 semillas (`evidencias/evaluacion.txt`):

| Configuración | Ataques detectados | Falsos positivos |
|---|---|---|
| A: 5 fallos seguidos | 38/40 | 20 |
| B: ventana 2 min | 20/40 | 0 |
| B: ventana 5 min | 27/40 | 0 |
| **B: ventana 15 min (elegida)** | **40/40** | **0** |

La hipótesis inicial (5 fallos en 2 min) quedó contradicha por los datos. Detalles en la nota técnica.

## Pruebas
`python3 -m pytest -v` → 16 aprobadas (`evidencias/pytest.txt`). Se comprobó además con tres
mutaciones deliberadas que las pruebas detectan errores (`evidencias/verificacion_mutaciones.txt`).

## Limitaciones conocidas 
Solo datos sintéticos; sin ataques distribuidos (muchas IPs/cuentas); el bloqueo no se aplica;
el contador A se retrasa si el dueño legítimo acierta durante el ataque.
