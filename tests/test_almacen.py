"""Tests del almacén JSON (persistencia en disco con tmp_path)."""

from pathlib import Path

import pytest

from gestor_tareas.almacen import (
    RUTA_POR_DEFECTO,
    VARIABLE_ENTORNO,
    AlmacenJSON,
    ErrorDeAlmacen,
    ruta_por_defecto,
)
from gestor_tareas.modelos import Prioridad, Tarea


def test_cargar_archivo_inexistente_devuelve_lista_vacia(tmp_path: Path) -> None:
    almacen = AlmacenJSON(tmp_path / "no-existe.json")
    assert almacen.cargar() == []


def test_guardar_y_cargar_ida_y_vuelta(tmp_path: Path) -> None:
    almacen = AlmacenJSON(tmp_path / "tareas.json")
    tareas = [
        Tarea(id=1, descripcion="Comprar café", prioridad=Prioridad.ALTA),
        Tarea(id=2, descripcion="Leer", completada=True),
        Tarea(id=3, descripcion="Con fecha límite", vence="2026-08-01"),
    ]
    almacen.guardar(tareas)
    assert almacen.cargar() == tareas


def test_guardar_incluye_el_campo_vence(tmp_path: Path) -> None:
    ruta = tmp_path / "tareas.json"
    AlmacenJSON(ruta).guardar([Tarea(id=1, descripcion="x", vence="2026-08-01")])
    assert '"vence": "2026-08-01"' in ruta.read_text(encoding="utf-8")


def test_cargar_archivo_de_version_1_0_0_sin_vence(tmp_path: Path) -> None:
    ruta = tmp_path / "tareas.json"
    ruta.write_text(
        '[{"id": 1, "descripcion": "Antigua", "prioridad": "alta", '
        '"completada": false, "creada": "2026-01-01T00:00:00"}]',
        encoding="utf-8",
    )
    tareas = AlmacenJSON(ruta).cargar()
    assert len(tareas) == 1
    assert tareas[0].vence is None
    assert tareas[0].descripcion == "Antigua"


def test_guardar_lista_vacia(tmp_path: Path) -> None:
    almacen = AlmacenJSON(tmp_path / "tareas.json")
    almacen.guardar([])
    assert almacen.cargar() == []


def test_guardar_crea_directorios_intermedios(tmp_path: Path) -> None:
    ruta = tmp_path / "carpeta" / "anidada" / "tareas.json"
    AlmacenJSON(ruta).guardar([Tarea(id=1, descripcion="x")])
    assert ruta.exists()


def test_guardar_conserva_caracteres_no_ascii(tmp_path: Path) -> None:
    ruta = tmp_path / "tareas.json"
    AlmacenJSON(ruta).guardar([Tarea(id=1, descripcion="Café ñandú ✓")])
    assert "Café ñandú ✓" in ruta.read_text(encoding="utf-8")


def test_cargar_json_invalido_lanza_error(tmp_path: Path) -> None:
    ruta = tmp_path / "tareas.json"
    ruta.write_text("{esto no es json", encoding="utf-8")
    with pytest.raises(ErrorDeAlmacen):
        AlmacenJSON(ruta).cargar()


def test_cargar_json_que_no_es_lista_lanza_error(tmp_path: Path) -> None:
    ruta = tmp_path / "tareas.json"
    ruta.write_text('{"id": 1}', encoding="utf-8")
    with pytest.raises(ErrorDeAlmacen):
        AlmacenJSON(ruta).cargar()


def test_cargar_tarea_mal_formada_lanza_error(tmp_path: Path) -> None:
    ruta = tmp_path / "tareas.json"
    ruta.write_text('[{"descripcion": "sin id"}]', encoding="utf-8")
    with pytest.raises(ErrorDeAlmacen):
        AlmacenJSON(ruta).cargar()


def test_ruta_acepta_cadena(tmp_path: Path) -> None:
    almacen = AlmacenJSON(str(tmp_path / "tareas.json"))
    assert isinstance(almacen.ruta, Path)


def test_ruta_por_defecto_sin_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(VARIABLE_ENTORNO, raising=False)
    assert ruta_por_defecto() == RUTA_POR_DEFECTO


def test_ruta_por_defecto_con_variable(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    ruta = tmp_path / "personalizada.json"
    monkeypatch.setenv(VARIABLE_ENTORNO, str(ruta))
    assert ruta_por_defecto() == ruta


def test_almacen_usa_variable_de_entorno(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    ruta = tmp_path / "desde-entorno.json"
    monkeypatch.setenv(VARIABLE_ENTORNO, str(ruta))
    assert AlmacenJSON().ruta == ruta


def test_ruta_explicita_tiene_precedencia(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv(VARIABLE_ENTORNO, str(tmp_path / "entorno.json"))
    explicita = tmp_path / "explicita.json"
    assert AlmacenJSON(explicita).ruta == explicita
