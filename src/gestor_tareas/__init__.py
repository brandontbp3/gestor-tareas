"""Gestor de tareas por línea de comandos con persistencia en JSON.

Expone los modelos de dominio principales y la versión del paquete.
"""

from gestor_tareas.modelos import Prioridad, Tarea

__version__ = "1.1.0"

__all__ = ["Prioridad", "Tarea", "__version__"]
