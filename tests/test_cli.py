"""Tests de la interfaz de línea de comandos (invocando main() con capsys)."""

import json
from datetime import date
from pathlib import Path

import pytest

from gestor_tareas import __version__
from gestor_tareas.almacen import VARIABLE_ENTORNO
from gestor_tareas.cli import main

HOY = date(2026, 7, 18)
"""Fecha fija usada como «hoy» en los tests que fijan la fecha actual."""


@pytest.fixture
def hoy_fijo(monkeypatch: pytest.MonkeyPatch) -> date:
    """Fija la fecha «hoy» que usa la CLI para que los tests sean deterministas."""
    monkeypatch.setattr("gestor_tareas.cli.hoy_por_defecto", lambda: HOY)
    return HOY


@pytest.fixture
def archivo(tmp_path: Path) -> Path:
    """Ruta temporal para el archivo de tareas de cada test."""
    return tmp_path / "tareas.json"


def ejecutar(archivo: Path, *argumentos: str) -> int:
    """Invoca main() apuntando al archivo temporal y devuelve el código de salida."""
    return main(["--archivo", str(archivo), *argumentos])


def test_agregar_imprime_confirmacion(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    codigo = ejecutar(archivo, "agregar", "Estudiar Python")
    salida = capsys.readouterr().out
    assert codigo == 0
    assert "Tarea #1 agregada: Estudiar Python" in salida


def test_agregar_persiste_en_el_archivo(archivo: Path) -> None:
    ejecutar(archivo, "agregar", "Comprar café", "--prioridad", "alta")
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    assert len(datos) == 1
    assert datos[0]["descripcion"] == "Comprar café"
    assert datos[0]["prioridad"] == "alta"
    assert datos[0]["completada"] is False


def test_agregar_descripcion_vacia_devuelve_1(
    archivo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    codigo = ejecutar(archivo, "agregar", "   ")
    assert codigo == 1
    assert "Error" in capsys.readouterr().err


def test_agregar_prioridad_invalida_devuelve_2(archivo: Path) -> None:
    with pytest.raises(SystemExit) as excinfo:
        ejecutar(archivo, "agregar", "x", "--prioridad", "urgente")
    assert excinfo.value.code == 2


def test_listar_sin_tareas(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    codigo = ejecutar(archivo, "listar")
    assert codigo == 0
    assert "No hay tareas." in capsys.readouterr().out


def test_listar_muestra_tabla(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ejecutar(archivo, "agregar", "Primera")
    ejecutar(archivo, "agregar", "Segunda", "--prioridad", "baja")
    capsys.readouterr()  # descarta la salida de los agregar
    codigo = ejecutar(archivo, "listar")
    salida = capsys.readouterr().out
    assert codigo == 0
    assert "Descripción" in salida
    assert "Primera" in salida
    assert "Segunda" in salida
    assert "Pendiente" in salida


def test_listar_pendientes_oculta_completadas(
    archivo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ejecutar(archivo, "agregar", "Hecha")
    ejecutar(archivo, "agregar", "Pendiente")
    ejecutar(archivo, "completar", "1")
    capsys.readouterr()
    ejecutar(archivo, "listar", "--pendientes")
    salida = capsys.readouterr().out
    assert "Pendiente" in salida
    assert "Hecha" not in salida


def test_listar_filtra_por_prioridad(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ejecutar(archivo, "agregar", "Importante", "--prioridad", "alta")
    ejecutar(archivo, "agregar", "Trivial", "--prioridad", "baja")
    capsys.readouterr()
    ejecutar(archivo, "listar", "--prioridad", "alta")
    salida = capsys.readouterr().out
    assert "Importante" in salida
    assert "Trivial" not in salida


def test_completar_marca_la_tarea(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ejecutar(archivo, "agregar", "Tarea")
    codigo = ejecutar(archivo, "completar", "1")
    assert codigo == 0
    assert "Tarea #1 completada." in capsys.readouterr().out
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    assert datos[0]["completada"] is True


def test_completar_inexistente_devuelve_1(
    archivo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    codigo = ejecutar(archivo, "completar", "99")
    assert codigo == 1
    assert "No existe la tarea #99" in capsys.readouterr().err


def test_eliminar_borra_la_tarea(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ejecutar(archivo, "agregar", "Para borrar")
    codigo = ejecutar(archivo, "eliminar", "1")
    assert codigo == 0
    assert "Tarea #1 eliminada." in capsys.readouterr().out
    assert json.loads(archivo.read_text(encoding="utf-8")) == []


def test_eliminar_inexistente_devuelve_1(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    codigo = ejecutar(archivo, "eliminar", "42")
    assert codigo == 1
    assert "No existe la tarea #42" in capsys.readouterr().err


def test_archivo_dañado_devuelve_1(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    archivo.write_text("no es json", encoding="utf-8")
    codigo = ejecutar(archivo, "listar")
    assert codigo == 1
    assert "Error" in capsys.readouterr().err


def test_usa_variable_de_entorno_sin_argumento(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    ruta = tmp_path / "desde-entorno.json"
    monkeypatch.setenv(VARIABLE_ENTORNO, str(ruta))
    codigo = main(["agregar", "Vía variable de entorno"])
    assert codigo == 0
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    assert datos[0]["descripcion"] == "Vía variable de entorno"


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])
    assert excinfo.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_sin_comando_devuelve_2() -> None:
    with pytest.raises(SystemExit) as excinfo:
        main([])
    assert excinfo.value.code == 2


def test_agregar_con_vence_imprime_y_persiste(
    archivo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    codigo = ejecutar(archivo, "agregar", "Renovar el DNI", "--vence", "2026-08-01")
    assert codigo == 0
    assert "Tarea #1 agregada: Renovar el DNI (vence 2026-08-01)" in capsys.readouterr().out
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    assert datos[0]["vence"] == "2026-08-01"


def test_agregar_sin_vence_guarda_nulo(archivo: Path) -> None:
    ejecutar(archivo, "agregar", "Sin fecha")
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    assert datos[0]["vence"] is None


def test_agregar_vence_invalida_devuelve_2(
    archivo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as excinfo:
        ejecutar(archivo, "agregar", "x", "--vence", "01-08-2026")
    assert excinfo.value.code == 2
    assert "AAAA-MM-DD" in capsys.readouterr().err


def test_listar_muestra_columna_vence(
    archivo: Path, capsys: pytest.CaptureFixture[str], hoy_fijo: date
) -> None:
    ejecutar(archivo, "agregar", "Sin fecha")
    ejecutar(archivo, "agregar", "Con fecha", "--vence", "2026-12-31")
    capsys.readouterr()
    ejecutar(archivo, "listar")
    salida = capsys.readouterr().out
    assert "Vence" in salida
    assert "2026-12-31" in salida
    assert "-" in salida  # las tareas sin fecha muestran un guion
    assert "¡VENCIDA!" not in salida


def test_listar_marca_las_vencidas(
    archivo: Path, capsys: pytest.CaptureFixture[str], hoy_fijo: date
) -> None:
    ejecutar(archivo, "agregar", "Atrasada", "--vence", "2026-07-17")
    ejecutar(archivo, "agregar", "Vence hoy", "--vence", "2026-07-18")
    capsys.readouterr()
    ejecutar(archivo, "listar")
    lineas = capsys.readouterr().out.splitlines()
    linea_atrasada = next(linea for linea in lineas if "Atrasada" in linea)
    linea_hoy = next(linea for linea in lineas if "Vence hoy" in linea)
    assert "2026-07-17 ¡VENCIDA!" in linea_atrasada
    assert "¡VENCIDA!" not in linea_hoy  # vence hoy: todavía no está vencida


def test_listar_no_marca_vencida_una_completada(
    archivo: Path, capsys: pytest.CaptureFixture[str], hoy_fijo: date
) -> None:
    ejecutar(archivo, "agregar", "Cerrada a tiempo", "--vence", "2026-01-01")
    ejecutar(archivo, "completar", "1")
    capsys.readouterr()
    ejecutar(archivo, "listar")
    assert "¡VENCIDA!" not in capsys.readouterr().out


def test_listar_carga_archivo_de_version_1_0_0(
    archivo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    tareas_antiguas = [
        {
            "id": 1,
            "descripcion": "Guardada con 1.0.0",
            "prioridad": "alta",
            "completada": False,
            "creada": "2026-01-01T00:00:00",
        }
    ]
    archivo.write_text(json.dumps(tareas_antiguas), encoding="utf-8")
    codigo = ejecutar(archivo, "listar")
    salida = capsys.readouterr().out
    assert codigo == 0
    assert "Guardada con 1.0.0" in salida
    assert "¡VENCIDA!" not in salida


def test_editar_descripcion(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ejecutar(archivo, "agregar", "Original")
    codigo = ejecutar(archivo, "editar", "1", "--descripcion", "Corregida")
    assert codigo == 0
    assert "Tarea #1 actualizada." in capsys.readouterr().out
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    assert datos[0]["descripcion"] == "Corregida"


def test_editar_prioridad_y_vence(archivo: Path) -> None:
    ejecutar(archivo, "agregar", "Tarea")
    ejecutar(archivo, "editar", "1", "--prioridad", "alta", "--vence", "2026-09-15")
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    assert datos[0]["prioridad"] == "alta"
    assert datos[0]["vence"] == "2026-09-15"


def test_editar_sin_vence_quita_la_fecha(archivo: Path) -> None:
    ejecutar(archivo, "agregar", "Tarea", "--vence", "2026-08-01")
    ejecutar(archivo, "editar", "1", "--sin-vence")
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    assert datos[0]["vence"] is None


def test_editar_sin_opciones_devuelve_2(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ejecutar(archivo, "agregar", "Tarea")
    capsys.readouterr()
    with pytest.raises(SystemExit) as excinfo:
        ejecutar(archivo, "editar", "1")
    assert excinfo.value.code == 2
    assert "al menos una opción" in capsys.readouterr().err


def test_editar_vence_y_sin_vence_devuelve_2(archivo: Path) -> None:
    ejecutar(archivo, "agregar", "Tarea")
    with pytest.raises(SystemExit) as excinfo:
        ejecutar(archivo, "editar", "1", "--vence", "2026-08-01", "--sin-vence")
    assert excinfo.value.code == 2


def test_editar_vence_invalida_devuelve_2(
    archivo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ejecutar(archivo, "agregar", "Tarea")
    capsys.readouterr()
    with pytest.raises(SystemExit) as excinfo:
        ejecutar(archivo, "editar", "1", "--vence", "2026-13-40")
    assert excinfo.value.code == 2
    assert "AAAA-MM-DD" in capsys.readouterr().err


def test_editar_inexistente_devuelve_1(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    codigo = ejecutar(archivo, "editar", "99", "--descripcion", "x")
    assert codigo == 1
    assert "No existe la tarea #99" in capsys.readouterr().err


def test_estadisticas_sin_tareas(archivo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    codigo = ejecutar(archivo, "estadisticas")
    salida = capsys.readouterr().out
    assert codigo == 0
    assert "Total de tareas: 0" in salida
    assert "(0.0%)" in salida


def test_estadisticas_con_tareas(
    archivo: Path, capsys: pytest.CaptureFixture[str], hoy_fijo: date
) -> None:
    ejecutar(archivo, "agregar", "Vencida", "--prioridad", "alta", "--vence", "2026-07-01")
    ejecutar(archivo, "agregar", "Pendiente futura", "--vence", "2026-12-31")
    ejecutar(archivo, "agregar", "Hecha", "--prioridad", "baja")
    ejecutar(archivo, "completar", "3")
    capsys.readouterr()
    codigo = ejecutar(archivo, "estadisticas")
    salida = capsys.readouterr().out
    assert codigo == 0
    assert "Total de tareas: 3" in salida
    assert "Pendientes:      2" in salida
    assert "Completadas:     1 (33.3%)" in salida
    assert "Vencidas:        1" in salida
    assert "Por prioridad:" in salida
    assert "baja   1" in salida
    assert "media  1" in salida
    assert "alta   1" in salida
