"""Tests de la lógica de negocio (funciones puras de servicio)."""

import pytest

from gestor_tareas import servicio
from gestor_tareas.modelos import Prioridad, Tarea
from gestor_tareas.servicio import TareaNoEncontradaError


def test_agregar_asigna_id_incremental() -> None:
    tareas: list[Tarea] = []
    primera = servicio.agregar(tareas, "Primera tarea")
    segunda = servicio.agregar(tareas, "Segunda tarea")
    assert primera.id == 1
    assert segunda.id == 2
    assert len(tareas) == 2


def test_agregar_con_prioridad() -> None:
    tareas: list[Tarea] = []
    tarea = servicio.agregar(tareas, "Urgente", prioridad=Prioridad.ALTA)
    assert tarea.prioridad is Prioridad.ALTA
    assert tarea.completada is False


def test_agregar_recorta_espacios() -> None:
    tarea = servicio.agregar([], "  con espacios  ")
    assert tarea.descripcion == "con espacios"


@pytest.mark.parametrize("descripcion", ["", "   ", "\t\n"])
def test_agregar_descripcion_vacia_lanza_valueerror(descripcion: str) -> None:
    with pytest.raises(ValueError):
        servicio.agregar([], descripcion)


def test_agregar_tras_eliminar_no_reutiliza_el_id_mayor() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Uno")
    servicio.agregar(tareas, "Dos")
    servicio.eliminar(tareas, 1)
    nueva = servicio.agregar(tareas, "Tres")
    assert nueva.id == 3  # max(2) + 1, no se reutiliza el 1


def test_buscar_devuelve_la_tarea() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Objetivo")
    assert servicio.buscar(tareas, 1).descripcion == "Objetivo"


def test_buscar_inexistente_lanza_error() -> None:
    with pytest.raises(TareaNoEncontradaError):
        servicio.buscar([], 99)


def test_completar_tarea_existente() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Tarea")
    resultado = servicio.completar(tareas, 1)
    assert resultado.completada is True
    assert tareas[0].completada is True


def test_completar_es_idempotente() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Tarea")
    servicio.completar(tareas, 1)
    resultado = servicio.completar(tareas, 1)
    assert resultado.completada is True


def test_completar_inexistente_lanza_error() -> None:
    with pytest.raises(TareaNoEncontradaError) as excinfo:
        servicio.completar([], 99)
    assert excinfo.value.id_tarea == 99


def test_eliminar_tarea() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Para borrar")
    eliminada = servicio.eliminar(tareas, 1)
    assert eliminada.descripcion == "Para borrar"
    assert tareas == []


def test_eliminar_inexistente_lanza_error() -> None:
    with pytest.raises(TareaNoEncontradaError):
        servicio.eliminar([], 5)


def test_filtrar_sin_filtros_devuelve_todo() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Una")
    servicio.agregar(tareas, "Otra")
    assert servicio.filtrar(tareas) == tareas


def test_filtrar_solo_pendientes() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Hecha")
    servicio.agregar(tareas, "Pendiente")
    servicio.completar(tareas, 1)
    pendientes = servicio.filtrar(tareas, solo_pendientes=True)
    assert [tarea.descripcion for tarea in pendientes] == ["Pendiente"]


def test_filtrar_por_prioridad() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Alta", prioridad=Prioridad.ALTA)
    servicio.agregar(tareas, "Baja", prioridad=Prioridad.BAJA)
    altas = servicio.filtrar(tareas, prioridad=Prioridad.ALTA)
    assert [tarea.descripcion for tarea in altas] == ["Alta"]


def test_filtrar_combinado() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Alta hecha", prioridad=Prioridad.ALTA)
    servicio.agregar(tareas, "Alta pendiente", prioridad=Prioridad.ALTA)
    servicio.agregar(tareas, "Baja pendiente", prioridad=Prioridad.BAJA)
    servicio.completar(tareas, 1)
    resultado = servicio.filtrar(tareas, solo_pendientes=True, prioridad=Prioridad.ALTA)
    assert [tarea.descripcion for tarea in resultado] == ["Alta pendiente"]


def test_filtrar_devuelve_lista_nueva() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Única")
    resultado = servicio.filtrar(tareas)
    resultado.clear()
    assert len(tareas) == 1  # la lista original no se modifica
