# Registro de cambios

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y este proyecto se adhiere al [Versionado Semántico](https://semver.org/lang/es/).

## [1.0.0] - 2026-07-18

### Añadido

- Paquete `gestor_tareas` con layout `src/` y módulos separados: `modelos`,
  `almacen`, `servicio` y `cli`.
- Modelo de dominio con la dataclass `Tarea` y el enum `Prioridad`
  (baja/media/alta).
- Persistencia JSON configurable mediante el argumento `--archivo` o la
  variable de entorno `GESTOR_TAREAS_ARCHIVO`
  (por defecto `~/.gestor-tareas/tareas.json`).
- Comandos `agregar`, `listar` (con filtros `--pendientes` y `--prioridad`),
  `completar` y `eliminar`, con códigos de salida coherentes.
- Entry point de consola `gestor-tareas` definido en `pyproject.toml`.
- Argumentos globales `--version` y `-v/--verbose` (mensajes de depuración
  mediante `logging`).
- Suite de tests con pytest: unitarios de modelos, servicio y almacén
  (con `tmp_path`) y de la CLI invocando `main()` (con `capsys`).
- Integración continua con GitHub Actions: matriz de Python 3.10–3.13 con
  `ruff check`, `ruff format --check` y `pytest`.
- Configuración de ruff (lint y formato) en `pyproject.toml`.
- Licencia MIT y este registro de cambios.

### Cambiado

- Migración del script único `gestor.py` a un paquete instalable con
  `pyproject.toml` (PEP 621) y backend setuptools.
- Tests migrados de unittest a pytest, sin manipulación de `sys.path`.
