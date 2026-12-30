import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import detector as d
import generar_logs
import panel

T0 = datetime(2026, 12, 7, 10, 0, 0)
DOS_MIN = timedelta(minutes=2)


def ev(seg, usuario="ana", resultado="FAIL", ip="10.0.0.1"):
    return {"timestamp": T0 + timedelta(seconds=seg), "usuario": usuario,
            "ip": ip, "resultado": resultado}


# ---------- Casos normales ----------
def test_normal_pocos_fallos_no_marca():
    eventos = [ev(0), ev(10), ev(20, resultado="OK")]
    assert d.detectar_contador(eventos) == {}
    assert d.detectar_ventana(eventos) == {}


def test_normal_ataque_rapido_se_detecta_en_el_quinto_fallo():
    eventos = [ev(i * 3, "admin", ip="203.0.113.50") for i in range(10)]
    for marcadas in (d.detectar_contador(eventos), d.detectar_ventana(eventos)):
        assert list(marcadas) == ["admin"]
        assert marcadas["admin"] == (T0 + timedelta(seconds=12), "203.0.113.50")


def test_normal_ip_atribuida_es_la_del_atacante_aunque_dispare_otra():
    # 4 fallos del atacante + 1 fallo suelto de otra IP que cierra la cuenta atrás
    eventos = [ev(i, "carla", ip="198.51.100.7") for i in range(4)]
    eventos.append(ev(4, "carla", ip="192.168.1.20"))
    assert d.detectar_ventana(eventos)["carla"][1] == "198.51.100.7"
    assert d.detectar_contador(eventos)["carla"][1] == "198.51.100.7"


def test_normal_parametros_por_defecto():
    assert d.N_DEFECTO == 5
    assert d.VENTANA_DEFECTO == timedelta(minutes=15)
    assert d.BLOQUEO == timedelta(minutes=5)


# ---------- Casos límite ----------
def test_limite_n_menos_uno_no_marca():
    eventos = [ev(i) for i in range(4)]
    assert d.detectar_ventana(eventos) == {} and d.detectar_contador(eventos) == {}


def test_limite_ventana_exacta_inclusiva():
    # 5 fallos, el primero y el quinto separados exactamente 120 s -> se marca
    assert "ana" in d.detectar_ventana([ev(0), ev(30), ev(60), ev(90), ev(120)], ventana=DOS_MIN)
    # 121 s -> el primero sale de la ventana -> no se marca
    assert d.detectar_ventana([ev(0), ev(30), ev(60), ev(90), ev(121)], ventana=DOS_MIN) == {}


def test_limite_login_correcto_reinicia_contador():
    eventos = [ev(0), ev(1), ev(2), ev(3), ev(4, resultado="OK"), ev(5), ev(6), ev(7), ev(8)]
    assert d.detectar_contador(eventos) == {}


def test_limite_ataque_lento_ventana_corta_no_lo_ve_ventana_larga_si():
    eventos = [ev(i * 90, "carla") for i in range(12)]      # 1 fallo cada 90 s
    assert "carla" in d.detectar_contador(eventos)
    assert d.detectar_ventana(eventos, ventana=DOS_MIN) == {}   # limitación de 2 min
    assert "carla" in d.detectar_ventana(eventos)               # 15 min por defecto


def test_limite_cuenta_de_servicio_falso_positivo_del_contador():
    eventos = [ev(i * 3600, "servicio") for i in range(6)]   # 6 fallos, 1 por hora
    assert "servicio" in d.detectar_contador(eventos)         # falso positivo de A
    assert d.detectar_ventana(eventos) == {}                  # B no lo marca


# ---------- Fallos y recuperación ----------
def test_recuperacion_contador_se_retrasa_si_el_dueno_acierta_durante_el_ataque():
    # El login correcto del dueño reinicia A; la ventana B sí ve los 6 fallos
    eventos = [ev(0), ev(5), ev(10), ev(15, resultado="OK"), ev(20), ev(25), ev(30)]
    assert d.detectar_contador(eventos) == {}
    assert "ana" in d.detectar_ventana(eventos)


def test_fallo_filas_mal_formadas_se_descartan(tmp_path):
    f = tmp_path / "l.csv"
    f.write_text("timestamp,usuario,ip,resultado\n"
                 "2026-12-07T10:00:00,ana,1.1.1.1,FAIL\n"
                 "no-es-fecha,ana,1.1.1.1,FAIL\n"
                 "2026-12-07T10:00:05,,1.1.1.1,FAIL\n"
                 "2026-12-07T10:00:06,ana,1.1.1.1,QUIZAS\n"
                 "2026-12-07T10:00:07,ana\n")
    eventos, descartados = d.leer(f)
    assert len(eventos) == 1 and descartados == 4


def test_fallo_csv_sin_columnas(tmp_path):
    f = tmp_path / "l.csv"
    f.write_text("a,b\n1,2\n")
    with pytest.raises(ValueError):
        d.leer(f)


def test_fallo_csv_inexistente():
    with pytest.raises(FileNotFoundError):
        d.leer("no_existe.csv")


def test_fallo_parametros_invalidos_del_panel_vuelven_a_defecto():
    assert panel.parametros("n=abc&ventana=-5&estrategia=Z") == (5, 1, "B")
    assert panel.parametros("") == (5, 900, "B")


def test_registro_de_accion(tmp_path):
    log = tmp_path / "acciones.log"
    d.registrar_solucion({"admin": (T0, "203.0.113.50")}, ruta=log)
    linea = log.read_text()
    assert "BLOQUEO usuario=admin ip=203.0.113.50" in linea
    assert (T0 + d.BLOQUEO).isoformat() in linea


def test_generador_es_reproducible_y_contiene_los_escenarios():
    assert generar_logs.generar(42) == generar_logs.generar(42)
    usuarios = {fila[1] for fila in generar_logs.generar(42)}
    assert {"admin", "carla", "nuria", "servicio"} <= usuarios
