"""Tests de la interfaz de línea de comandos (invocando main() con capsys)."""

import json
from pathlib import Path

import pytest

from gestor_tareas.almacen import VARIABLE_ENTORNO
from gestor_tareas.cli import main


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
    assert "1.0.0" in capsys.readouterr().out


def test_sin_comando_devuelve_2() -> None:
    with pytest.raises(SystemExit) as excinfo:
        main([])
    assert excinfo.value.code == 2
