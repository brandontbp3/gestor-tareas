"""Lógica de negocio del gestor de tareas.

Funciones puras que operan sobre listas de :class:`~gestor_tareas.modelos.Tarea`
sin realizar entrada/salida.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

from gestor_tareas.modelos import Prioridad, Tarea


class TareaNoEncontradaError(Exception):
    """Se lanza cuando no existe ninguna tarea con el identificador indicado."""

    def __init__(self, id_tarea: int) -> None:
        super().__init__(f"No existe la tarea #{id_tarea}")
        self.id_tarea = id_tarea


def hoy_por_defecto() -> date:
    """Devuelve la fecha actual.

    Es el único punto donde se consulta «hoy», de modo que los tests pueden
    sustituirlo (o pasar ``hoy`` explícitamente) para obtener resultados
    deterministas.
    """
    return date.today()


def validar_fecha(texto: str) -> str:
    """Valida una fecha en formato ``AAAA-MM-DD`` y la devuelve normalizada.

    Args:
        texto: Fecha como texto, p. ej. ``"2026-08-01"``.

    Returns:
        La fecha en formato ISO ``AAAA-MM-DD`` (con ceros de relleno).

    Raises:
        ValueError: Si el texto no es una fecha válida en formato ``AAAA-MM-DD``.
    """
    try:
        fecha = datetime.strptime(texto, "%Y-%m-%d").date()
    except ValueError as exc:
        mensaje = f"Fecha inválida: {texto!r}. Usa el formato AAAA-MM-DD (p. ej. 2026-08-01)"
        raise ValueError(mensaje) from exc
    return fecha.isoformat()


def agregar(
    tareas: list[Tarea],
    descripcion: str,
    prioridad: Prioridad = Prioridad.MEDIA,
    vence: str | None = None,
) -> Tarea:
    """Crea una tarea nueva, la añade a la lista y la devuelve.

    El identificador asignado es el mayor existente más uno.

    Args:
        tareas: Lista de tareas a la que se añade la nueva.
        descripcion: Descripción de la tarea.
        prioridad: Prioridad de la tarea (por defecto media).
        vence: Fecha límite opcional en formato ``AAAA-MM-DD``.

    Raises:
        ValueError: Si la descripción está vacía o solo contiene espacios, o si
            la fecha límite no es válida.
    """
    descripcion = descripcion.strip()
    if not descripcion:
        raise ValueError("La descripción no puede estar vacía")
    if vence is not None:
        vence = validar_fecha(vence)
    nuevo_id = max((tarea.id for tarea in tareas), default=0) + 1
    tarea = Tarea(id=nuevo_id, descripcion=descripcion, prioridad=prioridad, vence=vence)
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


def editar(
    tareas: list[Tarea],
    id_tarea: int,
    descripcion: str | None = None,
    prioridad: Prioridad | None = None,
    vence: str | None = None,
    quitar_vence: bool = False,
) -> Tarea:
    """Modifica los campos indicados de una tarea y la devuelve.

    Los argumentos con valor ``None`` dejan el campo correspondiente sin
    cambios. La tarea no se modifica si alguna validación falla.

    Args:
        tareas: Lista de tareas donde buscar.
        id_tarea: Identificador de la tarea a editar.
        descripcion: Nueva descripción, o ``None`` para no cambiarla.
        prioridad: Nueva prioridad, o ``None`` para no cambiarla.
        vence: Nueva fecha límite en formato ``AAAA-MM-DD``, o ``None`` para
            no cambiarla.
        quitar_vence: Si es ``True``, elimina la fecha límite de la tarea.

    Raises:
        TareaNoEncontradaError: Si ninguna tarea tiene ese identificador.
        ValueError: Si no se indica ningún cambio, la descripción está vacía,
            la fecha límite no es válida o se indican ``vence`` y
            ``quitar_vence`` a la vez.
    """
    if descripcion is None and prioridad is None and vence is None and not quitar_vence:
        raise ValueError("Debes indicar al menos un cambio")
    if vence is not None and quitar_vence:
        raise ValueError("No se puede indicar una fecha límite y quitarla a la vez")
    if descripcion is not None:
        descripcion = descripcion.strip()
        if not descripcion:
            raise ValueError("La descripción no puede estar vacía")
    if vence is not None:
        vence = validar_fecha(vence)
    tarea = buscar(tareas, id_tarea)
    if descripcion is not None:
        tarea.descripcion = descripcion
    if prioridad is not None:
        tarea.prioridad = prioridad
    if vence is not None:
        tarea.vence = vence
    if quitar_vence:
        tarea.vence = None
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


def esta_vencida(tarea: Tarea, hoy: date | None = None) -> bool:
    """Indica si una tarea está vencida (pendiente y con fecha límite pasada).

    Las tareas completadas o sin fecha límite nunca se consideran vencidas, y
    una tarea que vence hoy todavía no está vencida.

    Args:
        tarea: Tarea a comprobar.
        hoy: Fecha usada como «hoy»; ``None`` usa :func:`hoy_por_defecto`.
    """
    if tarea.completada or tarea.vence is None:
        return False
    if hoy is None:
        hoy = hoy_por_defecto()
    return date.fromisoformat(tarea.vence) < hoy


@dataclass
class Estadisticas:
    """Resumen numérico de una lista de tareas."""

    total: int
    pendientes: int
    completadas: int
    porcentaje_completado: float
    vencidas: int
    por_prioridad: dict[Prioridad, int]


def calcular_estadisticas(tareas: list[Tarea], hoy: date | None = None) -> Estadisticas:
    """Calcula las estadísticas de una lista de tareas.

    El porcentaje completado se redondea a un decimal y es ``0.0`` cuando no
    hay tareas. El desglose por prioridad incluye siempre las tres prioridades,
    aunque su recuento sea cero.

    Args:
        tareas: Lista de tareas a resumir (no se modifica).
        hoy: Fecha usada como «hoy» para contar las vencidas; ``None`` usa
            :func:`hoy_por_defecto`.
    """
    if hoy is None:
        hoy = hoy_por_defecto()
    total = len(tareas)
    completadas = sum(1 for tarea in tareas if tarea.completada)
    porcentaje = round(100 * completadas / total, 1) if total else 0.0
    return Estadisticas(
        total=total,
        pendientes=total - completadas,
        completadas=completadas,
        porcentaje_completado=porcentaje,
        vencidas=sum(1 for tarea in tareas if esta_vencida(tarea, hoy)),
        por_prioridad={
            prioridad: sum(1 for tarea in tareas if tarea.prioridad is prioridad)
            for prioridad in Prioridad
        },
    )
