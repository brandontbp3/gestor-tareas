"""Lógica de negocio del gestor de tareas.

Funciones puras que operan sobre listas de :class:`~gestor_tareas.modelos.Tarea`
sin realizar entrada/salida.
"""

from __future__ import annotations

from gestor_tareas.modelos import Prioridad, Tarea


class TareaNoEncontradaError(Exception):
    """Se lanza cuando no existe ninguna tarea con el identificador indicado."""

    def __init__(self, id_tarea: int) -> None:
        super().__init__(f"No existe la tarea #{id_tarea}")
        self.id_tarea = id_tarea


def agregar(tareas: list[Tarea], descripcion: str, prioridad: Prioridad = Prioridad.MEDIA) -> Tarea:
    """Crea una tarea nueva, la añade a la lista y la devuelve.

    El identificador asignado es el mayor existente más uno.

    Raises:
        ValueError: Si la descripción está vacía o solo contiene espacios.
    """
    descripcion = descripcion.strip()
    if not descripcion:
        raise ValueError("La descripción no puede estar vacía")
    nuevo_id = max((tarea.id for tarea in tareas), default=0) + 1
    tarea = Tarea(id=nuevo_id, descripcion=descripcion, prioridad=prioridad)
    tareas.append(tarea)
    return tarea


def buscar(tareas: list[Tarea], id_tarea: int) -> Tarea:
    """Devuelve la tarea con el identificador indicado.

    Raises:
        TareaNoEncontradaError: Si ninguna tarea tiene ese identificador.
    """
    for tarea in tareas:
        if tarea.id == id_tarea:
            return tarea
    raise TareaNoEncontradaError(id_tarea)


def completar(tareas: list[Tarea], id_tarea: int) -> Tarea:
    """Marca una tarea como completada y la devuelve.

    Raises:
        TareaNoEncontradaError: Si ninguna tarea tiene ese identificador.
    """
    tarea = buscar(tareas, id_tarea)
    tarea.completada = True
    return tarea


def eliminar(tareas: list[Tarea], id_tarea: int) -> Tarea:
    """Elimina una tarea de la lista y devuelve la tarea eliminada.

    Raises:
        TareaNoEncontradaError: Si ninguna tarea tiene ese identificador.
    """
    tarea = buscar(tareas, id_tarea)
    tareas.remove(tarea)
    return tarea


def filtrar(
    tareas: list[Tarea],
    solo_pendientes: bool = False,
    prioridad: Prioridad | None = None,
) -> list[Tarea]:
    """Devuelve una lista nueva con las tareas que cumplen los filtros.

    Args:
        tareas: Lista de tareas a filtrar (no se modifica).
        solo_pendientes: Si es ``True``, excluye las tareas completadas.
        prioridad: Si se indica, solo incluye tareas con esa prioridad.
    """
    resultado = list(tareas)
    if solo_pendientes:
        resultado = [tarea for tarea in resultado if not tarea.completada]
    if prioridad is not None:
        resultado = [tarea for tarea in resultado if tarea.prioridad is prioridad]
    return resultado
