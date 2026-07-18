"""Tests de la lógica de negocio (funciones puras de servicio)."""

from datetime import date, timedelta

import pytest

from gestor_tareas import servicio
from gestor_tareas.modelos import Prioridad, Tarea
from gestor_tareas.servicio import TareaNoEncontradaError

HOY = date(2026, 7, 18)
"""Fecha fija usada como «hoy» para que los tests sean deterministas."""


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


def test_validar_fecha_devuelve_iso() -> None:
    assert servicio.validar_fecha("2026-08-01") == "2026-08-01"


def test_validar_fecha_normaliza_sin_ceros() -> None:
    assert servicio.validar_fecha("2026-8-1") == "2026-08-01"


@pytest.mark.parametrize(
    "texto",
    ["01-08-2026", "2026/08/01", "2026-13-01", "2026-02-30", "mañana", ""],
)
def test_validar_fecha_invalida_lanza_valueerror(texto: str) -> None:
    with pytest.raises(ValueError, match="AAAA-MM-DD"):
        servicio.validar_fecha(texto)


def test_agregar_con_vence() -> None:
    tarea = servicio.agregar([], "Con fecha", vence="2026-08-01")
    assert tarea.vence == "2026-08-01"


def test_agregar_sin_vence_deja_none() -> None:
    assert servicio.agregar([], "Sin fecha").vence is None


def test_agregar_vence_invalida_no_agrega_la_tarea() -> None:
    tareas: list[Tarea] = []
    with pytest.raises(ValueError):
        servicio.agregar(tareas, "x", vence="pronto")
    assert tareas == []


def test_esta_vencida_pendiente_con_fecha_pasada() -> None:
    tarea = Tarea(id=1, descripcion="x", vence="2026-07-17")
    assert servicio.esta_vencida(tarea, hoy=HOY) is True


def test_esta_vencida_no_cuenta_el_dia_actual() -> None:
    tarea = Tarea(id=1, descripcion="x", vence="2026-07-18")
    assert servicio.esta_vencida(tarea, hoy=HOY) is False


def test_esta_vencida_fecha_futura() -> None:
    tarea = Tarea(id=1, descripcion="x", vence="2026-12-31")
    assert servicio.esta_vencida(tarea, hoy=HOY) is False


def test_esta_vencida_completada_no_cuenta() -> None:
    tarea = Tarea(id=1, descripcion="x", vence="2020-01-01", completada=True)
    assert servicio.esta_vencida(tarea, hoy=HOY) is False


def test_esta_vencida_sin_fecha_limite() -> None:
    assert servicio.esta_vencida(Tarea(id=1, descripcion="x"), hoy=HOY) is False


def test_esta_vencida_usa_hoy_por_defecto() -> None:
    ayer = (date.today() - timedelta(days=1)).isoformat()
    assert servicio.esta_vencida(Tarea(id=1, descripcion="x", vence=ayer)) is True


def test_editar_descripcion_recorta_espacios() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Original")
    tarea = servicio.editar(tareas, 1, descripcion="  Nueva  ")
    assert tarea.descripcion == "Nueva"


def test_editar_prioridad() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Tarea")
    tarea = servicio.editar(tareas, 1, prioridad=Prioridad.ALTA)
    assert tarea.prioridad is Prioridad.ALTA


def test_editar_vence_normaliza_la_fecha() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Tarea")
    tarea = servicio.editar(tareas, 1, vence="2026-8-1")
    assert tarea.vence == "2026-08-01"


def test_editar_quitar_vence() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Tarea", vence="2026-08-01")
    tarea = servicio.editar(tareas, 1, quitar_vence=True)
    assert tarea.vence is None


def test_editar_varios_campos_a_la_vez() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Original")
    tarea = servicio.editar(
        tareas, 1, descripcion="Nueva", prioridad=Prioridad.BAJA, vence="2026-09-15"
    )
    assert tarea.descripcion == "Nueva"
    assert tarea.prioridad is Prioridad.BAJA
    assert tarea.vence == "2026-09-15"


def test_editar_sin_cambios_lanza_valueerror() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Tarea")
    with pytest.raises(ValueError, match="al menos un cambio"):
        servicio.editar(tareas, 1)


def test_editar_vence_y_quitar_vence_lanza_valueerror() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Tarea")
    with pytest.raises(ValueError):
        servicio.editar(tareas, 1, vence="2026-08-01", quitar_vence=True)


def test_editar_descripcion_vacia_lanza_valueerror() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Tarea")
    with pytest.raises(ValueError):
        servicio.editar(tareas, 1, descripcion="   ")


def test_editar_vence_invalida_no_modifica_nada() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Original")
    with pytest.raises(ValueError):
        servicio.editar(tareas, 1, descripcion="Nueva", vence="no-es-fecha")
    assert tareas[0].descripcion == "Original"  # sin modificación parcial


def test_editar_inexistente_lanza_error() -> None:
    with pytest.raises(TareaNoEncontradaError):
        servicio.editar([], 99, descripcion="x")


def test_calcular_estadisticas_lista_vacia() -> None:
    estadisticas = servicio.calcular_estadisticas([], hoy=HOY)
    assert estadisticas.total == 0
    assert estadisticas.pendientes == 0
    assert estadisticas.completadas == 0
    assert estadisticas.porcentaje_completado == 0.0
    assert estadisticas.vencidas == 0
    assert estadisticas.por_prioridad == {
        Prioridad.BAJA: 0,
        Prioridad.MEDIA: 0,
        Prioridad.ALTA: 0,
    }


def test_calcular_estadisticas_lista_mixta() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Vencida", prioridad=Prioridad.ALTA, vence="2026-07-01")
    servicio.agregar(tareas, "Pendiente futura", vence="2026-12-31")
    servicio.agregar(tareas, "Hecha", prioridad=Prioridad.BAJA)
    servicio.completar(tareas, 3)
    estadisticas = servicio.calcular_estadisticas(tareas, hoy=HOY)
    assert estadisticas.total == 3
    assert estadisticas.pendientes == 2
    assert estadisticas.completadas == 1
    assert estadisticas.porcentaje_completado == 33.3
    assert estadisticas.vencidas == 1
    assert estadisticas.por_prioridad == {
        Prioridad.BAJA: 1,
        Prioridad.MEDIA: 1,
        Prioridad.ALTA: 1,
    }


def test_calcular_estadisticas_todo_completado() -> None:
    tareas: list[Tarea] = []
    servicio.agregar(tareas, "Única", vence="2020-01-01")
    servicio.completar(tareas, 1)
    estadisticas = servicio.calcular_estadisticas(tareas, hoy=HOY)
    assert estadisticas.porcentaje_completado == 100.0
    assert estadisticas.vencidas == 0  # completada: no cuenta como vencida
