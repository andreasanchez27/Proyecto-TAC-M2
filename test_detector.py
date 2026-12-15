import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import detector as d
import panel

T0 = datetime(2026, 12, 7, 10, 0, 0)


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


# ---------- Casos límite ----------
def test_limite_n_menos_uno_no_marca():
    eventos = [ev(i) for i in range(4)]
    assert d.detectar_ventana(eventos) == {} and d.detectar_contador(eventos) == {}


def test_limite_ventana_exacta_inclusiva():
    # 5 fallos, el primero y el quinto separados exactamente 120 s -> se marca
    assert "ana" in d.detectar_ventana([ev(0), ev(30), ev(60), ev(90), ev(120)])
    # 121 s -> el primero sale de la ventana -> no se marca
    assert d.detectar_ventana([ev(0), ev(30), ev(60), ev(90), ev(121)]) == {}


def test_limite_login_correcto_reinicia_contador():
    eventos = [ev(0), ev(1), ev(2), ev(3), ev(4, resultado="OK"), ev(5), ev(6), ev(7), ev(8)]
    assert d.detectar_contador(eventos) == {}


def test_limite_ataque_lento_solo_lo_detecta_el_contador():
    # Limitación conocida de la ventana de 2 min: 1 fallo cada 90 s
    eventos = [ev(i * 90, "carla") for i in range(12)]
    assert "carla" in d.detectar_contador(eventos)
    assert d.detectar_ventana(eventos) == {}
    assert "carla" in d.detectar_ventana(eventos, ventana=timedelta(minutes=15))


# ---------- Fallos y recuperación ----------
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


def test_fallo_parametros_invalidos_del_panel_vuelven_a_defecto():
    assert panel.parametros("n=abc&ventana=-5&estrategia=Z") == (5, 1, "B")


def test_registro_de_accion(tmp_path):
    log = tmp_path / "acciones.log"
    d.registrar_solucion({"admin": (T0, "203.0.113.50")}, ruta=log)
    linea = log.read_text()
    assert "BLOQUEO usuario=admin ip=203.0.113.50" in linea
    assert (T0 + d.BLOQUEO).isoformat() in linea
