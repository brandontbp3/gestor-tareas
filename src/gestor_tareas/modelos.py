"""Modelos de dominio del gestor de tareas."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class Prioridad(str, Enum):
    """Nivel de prioridad de una tarea."""

    BAJA = "baja"
    MEDIA = "media"
    ALTA = "alta"

    def __str__(self) -> str:
        """Devuelve el valor textual de la prioridad (p. ej. ``"alta"``)."""
        return self.value


def _ahora() -> str:
    """Devuelve la fecha y hora actuales en formato ISO 8601 con precisión de segundos."""
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class Tarea:
    """Una tarea con identificador, descripción, prioridad y estado de completado."""

    id: int
    descripcion: str
    prioridad: Prioridad = Prioridad.MEDIA
    completada: bool = False
    creada: str = field(default_factory=_ahora)

    def a_dict(self) -> dict[str, Any]:
        """Convierte la tarea en un diccionario serializable a JSON."""
        return {
            "id": self.id,
            "descripcion": self.descripcion,
            "prioridad": self.prioridad.value,
            "completada": self.completada,
            "creada": self.creada,
        }

    @classmethod
    def desde_dict(cls, datos: dict[str, Any]) -> Tarea:
        """Crea una tarea a partir de un diccionario (p. ej. leído de JSON).

        Args:
            datos: Diccionario con al menos las claves ``id`` y ``descripcion``.

        Raises:
            KeyError: Si falta algún campo obligatorio.
            ValueError: Si la prioridad no es uno de los valores admitidos.
        """
        return cls(
            id=int(datos["id"]),
            descripcion=str(datos["descripcion"]),
            prioridad=Prioridad(datos.get("prioridad", Prioridad.MEDIA)),
            completada=bool(datos.get("completada", False)),
            creada=str(datos.get("creada", _ahora())),
        )
