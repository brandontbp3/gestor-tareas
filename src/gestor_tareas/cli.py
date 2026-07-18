"""Interfaz de línea de comandos del gestor de tareas.

Códigos de salida:
    0: la operación terminó correctamente.
    1: error de ejecución (tarea inexistente, archivo dañado, datos inválidos).
    2: error de uso (argumentos incorrectos; lo gestiona ``argparse``).
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from gestor_tareas import __version__
from gestor_tareas.almacen import VARIABLE_ENTORNO, AlmacenJSON, ErrorDeAlmacen
from gestor_tareas.modelos import Prioridad, Tarea
from gestor_tareas.servicio import TareaNoEncontradaError, agregar, completar, eliminar, filtrar

logger = logging.getLogger(__name__)


def _configurar_consola() -> None:
    """Reconfigura la salida estándar a UTF-8.

    La consola de Windows usa cp1252 por defecto y no soporta caracteres como
    «✓». Se usa ``errors="replace"`` para que imprimir nunca falle.
    """
    for flujo in (sys.stdout, sys.stderr):
        codificacion = getattr(flujo, "encoding", None)
        if hasattr(flujo, "reconfigure") and codificacion and codificacion.lower() != "utf-8":
            flujo.reconfigure(encoding="utf-8", errors="replace")


def _formatear_tabla(tareas: list[Tarea]) -> str:
    """Devuelve las tareas formateadas como una tabla de texto."""
    lineas = [f"{'ID':<4} {'Estado':<10} {'Prioridad':<10} Descripción", "-" * 60]
    for tarea in tareas:
        estado = "✓ Hecha" if tarea.completada else "Pendiente"
        lineas.append(f"{tarea.id:<4} {estado:<10} {tarea.prioridad.value:<10} {tarea.descripcion}")
    return "\n".join(lineas)


def crear_parser() -> argparse.ArgumentParser:
    """Construye el analizador de argumentos de la CLI."""
    parser = argparse.ArgumentParser(
        prog="gestor-tareas",
        description="Gestor de tareas por línea de comandos con persistencia en JSON.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "--archivo",
        type=Path,
        default=None,
        metavar="RUTA",
        help=(
            "Ruta del archivo JSON de tareas (por defecto ~/.gestor-tareas/tareas.json, "
            f"configurable también con la variable de entorno {VARIABLE_ENTORNO})"
        ),
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Muestra mensajes de depuración",
    )
    subparsers = parser.add_subparsers(dest="comando", required=True)

    p_agregar = subparsers.add_parser("agregar", help="Agregar una nueva tarea")
    p_agregar.add_argument("descripcion", help="Descripción de la tarea")
    p_agregar.add_argument(
        "-p",
        "--prioridad",
        choices=[prioridad.value for prioridad in Prioridad],
        default=Prioridad.MEDIA.value,
        help="Prioridad de la tarea (por defecto: media)",
    )

    p_listar = subparsers.add_parser("listar", help="Listar tareas")
    p_listar.add_argument(
        "--pendientes",
        action="store_true",
        help="Mostrar solo tareas pendientes",
    )
    p_listar.add_argument(
        "--prioridad",
        choices=[prioridad.value for prioridad in Prioridad],
        default=None,
        help="Mostrar solo tareas con esta prioridad",
    )

    p_completar = subparsers.add_parser("completar", help="Marcar una tarea como hecha")
    p_completar.add_argument("id", type=int, help="Identificador de la tarea")

    p_eliminar = subparsers.add_parser("eliminar", help="Eliminar una tarea")
    p_eliminar.add_argument("id", type=int, help="Identificador de la tarea")

    return parser


def _ejecutar_comando(args: argparse.Namespace, almacen: AlmacenJSON) -> int:
    """Ejecuta el subcomando indicado en ``args`` y devuelve el código de salida."""
    tareas = almacen.cargar()

    if args.comando == "agregar":
        tarea = agregar(tareas, args.descripcion, Prioridad(args.prioridad))
        almacen.guardar(tareas)
        print(f"Tarea #{tarea.id} agregada: {tarea.descripcion}")
    elif args.comando == "listar":
        prioridad = Prioridad(args.prioridad) if args.prioridad else None
        filtradas = filtrar(tareas, solo_pendientes=args.pendientes, prioridad=prioridad)
        if not filtradas:
            print("No hay tareas.")
        else:
            print(_formatear_tabla(filtradas))
    elif args.comando == "completar":
        tarea = completar(tareas, args.id)
        almacen.guardar(tareas)
        print(f"Tarea #{tarea.id} completada.")
    elif args.comando == "eliminar":
        tarea = eliminar(tareas, args.id)
        almacen.guardar(tareas)
        print(f"Tarea #{tarea.id} eliminada.")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada de la CLI.

    Args:
        argv: Argumentos de línea de comandos; ``None`` usa ``sys.argv[1:]``.

    Returns:
        Código de salida del proceso (0 éxito, 1 error de ejecución).
    """
    _configurar_consola()
    parser = crear_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
    )
    almacen = AlmacenJSON(args.archivo)
    logger.debug("Usando archivo de tareas: %s", almacen.ruta)
    try:
        return _ejecutar_comando(args, almacen)
    except (ErrorDeAlmacen, TareaNoEncontradaError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
