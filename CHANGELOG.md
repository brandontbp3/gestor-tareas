# Registro de cambios

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y este proyecto se adhiere al [Versionado Semántico](https://semver.org/lang/es/).

## [1.1.0] - 2026-07-18

### Añadido

- Fecha límite opcional por tarea: `agregar "X" --vence AAAA-MM-DD`, con
  validación del formato (mensaje de error claro y código de salida 2 si la
  fecha es inválida). El campo se guarda en el JSON como `vence`
  (fecha ISO o `null`).
- Columna `Vence` en `listar`, con la marca `¡VENCIDA!` junto a la fecha de
  las tareas pendientes cuya fecha límite ya pasó.
- Nuevo comando `editar <id>` con las opciones `--descripcion`, `--prioridad`,
  `--vence AAAA-MM-DD` y `--sin-vence` (quita la fecha límite); requiere al
  menos una opción y avisa con claridad si la tarea no existe.
- Nuevo comando `estadisticas`: total de tareas, pendientes, completadas,
  porcentaje completado, vencidas y desglose por prioridad.
- Funciones de servicio `editar`, `esta_vencida`, `calcular_estadisticas`
  (con la dataclass `Estadisticas`), `validar_fecha` y `hoy_por_defecto`
  (punto único e inyectable para obtener la fecha «hoy», lo que permite tests
  deterministas).

### Cambiado

- El modelo `Tarea` incorpora el campo opcional `vence`; los archivos JSON
  guardados con la versión 1.0.0 (sin ese campo) se cargan sin cambios.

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
