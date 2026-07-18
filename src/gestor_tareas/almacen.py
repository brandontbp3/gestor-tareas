"""Persistencia de tareas en un archivo JSON."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path

from gestor_tareas.modelos import Tarea

logger = logging.getLogger(__name__)

VARIABLE_ENTORNO = "GESTOR_TAREAS_ARCHIVO"
"""Variable de entorno que permite configurar la ruta del archivo de tareas."""

RUTA_POR_DEFECTO = Path.home() / ".gestor-tareas" / "tareas.json"
"""Ruta usada cuando no se indica otra ni existe la variable de entorno."""


class ErrorDeAlmacen(Exception):
    """Error al leer o interpretar el archivo de tareas."""


def ruta_por_defecto() -> Path:
    """Resuelve la ruta del archivo de tareas cuando no se pasa una explícita.

    Orden de precedencia: la variable de entorno ``GESTOR_TAREAS_ARCHIVO`` y,
    en su defecto, ``~/.gestor-tareas/tareas.json``.
    """
    valor = os.environ.get(VARIABLE_ENTORNO)
    if valor:
        return Path(valor)
    return RUTA_POR_DEFECTO


class AlmacenJSON:
    """Almacén de tareas respaldado por un archivo JSON.

    Args:
        ruta: Ruta del archivo de tareas. Si es ``None``, se resuelve con
            :func:`ruta_por_defecto` (variable de entorno o ruta estándar).
    """

    def __init__(self, ruta: Path | str | None = None) -> None:
        self.ruta: Path = Path(ruta) if ruta is not None else ruta_por_defecto()

    def cargar(self) -> list[Tarea]:
        """Carga las tareas del archivo. Devuelve una lista vacía si no existe.

        Raises:
            ErrorDeAlmacen: Si el archivo no contiene JSON válido o su
                estructura no es una lista de tareas.
        """
        if not self.ruta.exists():
            logger.debug("El archivo %s no existe; se devuelve una lista vacía", self.ruta)
            return []
        try:
            with open(self.ruta, encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except json.JSONDecodeError as exc:
            mensaje = f"El archivo {self.ruta} no contiene JSON válido: {exc}"
            raise ErrorDeAlmacen(mensaje) from exc
        if not isinstance(datos, list):
            raise ErrorDeAlmacen(f"El archivo {self.ruta} no contiene una lista de tareas")
        try:
            tareas = [Tarea.desde_dict(elemento) for elemento in datos]
        except (KeyError, TypeError, ValueError) as exc:
            mensaje = f"El archivo {self.ruta} contiene una tarea mal formada: {exc}"
            raise ErrorDeAlmacen(mensaje) from exc
        logger.debug("Cargadas %d tareas desde %s", len(tareas), self.ruta)
        return tareas

    def guardar(self, tareas: list[Tarea]) -> None:
        """Guarda la lista de tareas, creando los directorios que hagan falta."""
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with open(self.ruta, "w", encoding="utf-8") as archivo:
            json.dump([tarea.a_dict() for tarea in tareas], archivo, ensure_ascii=False, indent=2)
        logger.debug("Guardadas %d tareas en %s", len(tareas), self.ruta)
