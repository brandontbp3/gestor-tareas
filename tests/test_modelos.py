"""Tests de los modelos de dominio."""

import pytest

from gestor_tareas.modelos import Prioridad, Tarea


def test_prioridad_valores() -> None:
    assert [prioridad.value for prioridad in Prioridad] == ["baja", "media", "alta"]


def test_prioridad_str_devuelve_el_valor() -> None:
    assert str(Prioridad.ALTA) == "alta"


def test_prioridad_invalida_lanza_valueerror() -> None:
    with pytest.raises(ValueError):
        Prioridad("urgente")


def test_tarea_valores_por_defecto() -> None:
    tarea = Tarea(id=1, descripcion="Estudiar Python")
    assert tarea.prioridad is Prioridad.MEDIA
    assert tarea.completada is False
    assert tarea.creada  # se asigna una marca de tiempo automáticamente


def test_a_dict_serializa_prioridad_como_texto() -> None:
    datos = Tarea(id=1, descripcion="x", prioridad=Prioridad.BAJA).a_dict()
    assert datos["prioridad"] == "baja"
    assert datos["completada"] is False


def test_conversion_ida_y_vuelta() -> None:
    tarea = Tarea(id=3, descripcion="Comprar café", prioridad=Prioridad.ALTA, completada=True)
    assert Tarea.desde_dict(tarea.a_dict()) == tarea


def test_desde_dict_con_campos_minimos() -> None:
    tarea = Tarea.desde_dict({"id": 7, "descripcion": "Mínima"})
    assert tarea.id == 7
    assert tarea.prioridad is Prioridad.MEDIA
    assert tarea.completada is False
    assert tarea.creada


def test_desde_dict_prioridad_invalida() -> None:
    with pytest.raises(ValueError):
        Tarea.desde_dict({"id": 1, "descripcion": "x", "prioridad": "urgente"})


def test_desde_dict_sin_campos_obligatorios() -> None:
    with pytest.raises(KeyError):
        Tarea.desde_dict({"descripcion": "sin id"})
