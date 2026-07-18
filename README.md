# Gestor de Tareas

[![CI](https://github.com/brandontbp3/gestor-tareas/actions/workflows/ci.yml/badge.svg)](https://github.com/brandontbp3/gestor-tareas/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green.svg)](LICENSE)
[![Tests: pytest](https://img.shields.io/badge/tests-pytest-0A9EDC.svg)](https://docs.pytest.org/)
[![Linter: ruff](https://img.shields.io/badge/linter-ruff-261230.svg)](https://docs.astral.sh/ruff/)

Aplicación de línea de comandos para gestionar tareas, escrita en Python puro
(sin dependencias externas). Las tareas se guardan en un archivo JSON local y
el proyecto está organizado como un paquete instalable con layout `src/`.

## Características

- Agregar tareas con prioridad (`baja`, `media` o `alta`) y fecha límite
  opcional (`--vence AAAA-MM-DD`).
- Listar tareas en formato tabla con columna `Vence` y marca `¡VENCIDA!`
  para las pendientes con fecha límite pasada, con filtros por estado y
  prioridad combinables.
- Marcar tareas como completadas y eliminarlas por identificador.
- Editar tareas existentes: descripción, prioridad y fecha límite
  (incluida su eliminación con `--sin-vence`).
- Estadísticas: totales, pendientes, completadas, porcentaje completado,
  vencidas y desglose por prioridad.
- Persistencia en JSON con ruta configurable: argumento `--archivo` o
  variable de entorno `GESTOR_TAREAS_ARCHIVO`
  (por defecto `~/.gestor-tareas/tareas.json`).
- Lógica de negocio pura (sin E/S) separada de la persistencia y de la CLI.
- Códigos de salida coherentes: `0` éxito, `1` error de ejecución,
  `2` error de uso.
- Salida UTF-8 también en la consola de Windows.

## Instalación

Requiere Python 3.10 o superior. Se recomienda usar un entorno virtual:

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -e .
```

La instalación crea el comando de consola `gestor-tareas`.

## Uso

```bash
# Agregar una tarea (prioridad media por defecto)
gestor-tareas agregar "Estudiar Python"
# Tarea #1 agregada: Estudiar Python

# Agregar una tarea con prioridad alta y fecha límite ya pasada
gestor-tareas agregar "Entregar informe" --prioridad alta --vence 2026-07-01
# Tarea #2 agregada: Entregar informe (vence 2026-07-01)

# Agregar una tarea con fecha límite (formato AAAA-MM-DD)
gestor-tareas agregar "Renovar el DNI" --vence 2026-08-01
# Tarea #3 agregada: Renovar el DNI (vence 2026-08-01)

# Listar todas las tareas (las pendientes con fecha límite pasada
# se marcan con ¡VENCIDA!)
gestor-tareas listar
# ID   Estado     Prioridad  Vence                 Descripción
# ---------------------------------------------------------------------------
# 1    Pendiente  media      -                     Estudiar Python
# 2    Pendiente  alta       2026-07-01 ¡VENCIDA!  Entregar informe
# 3    Pendiente  media      2026-08-01            Renovar el DNI

# Listar solo las pendientes, solo las de una prioridad, o ambas cosas
gestor-tareas listar --pendientes
gestor-tareas listar --prioridad alta
gestor-tareas listar --pendientes --prioridad alta

# Marcar una tarea como completada
gestor-tareas completar 1
# Tarea #1 completada.

# Editar una tarea (al menos una opción es obligatoria)
gestor-tareas editar 3 --descripcion "Renovar el pasaporte" --prioridad alta
gestor-tareas editar 3 --vence 2026-09-15
gestor-tareas editar 3 --sin-vence   # quita la fecha límite
# Tarea #3 actualizada.

# Ver estadísticas de las tareas
gestor-tareas estadisticas
# Total de tareas: 3
# Pendientes:      2
# Completadas:     1 (33.3%)
# Vencidas:        1
# Por prioridad:
#   baja   0
#   media  1
#   alta   2

# Eliminar una tarea
gestor-tareas eliminar 2
# Tarea #2 eliminada.
```

### Ubicación del archivo de tareas

Por defecto las tareas se guardan en `~/.gestor-tareas/tareas.json`. La ruta
puede cambiarse de dos maneras (el argumento tiene precedencia):

```bash
# Con el argumento --archivo
gestor-tareas --archivo ./mis-tareas.json listar

# Con la variable de entorno GESTOR_TAREAS_ARCHIVO
export GESTOR_TAREAS_ARCHIVO=./mis-tareas.json   # Linux / macOS
$env:GESTOR_TAREAS_ARCHIVO = ".\mis-tareas.json" # Windows (PowerShell)
gestor-tareas listar
```

## Desarrollo

Instala el paquete en modo editable con las dependencias de desarrollo:

```bash
pip install -e ".[dev]"
```

Ejecutar los tests:

```bash
pytest
```

Lint y formato con ruff:

```bash
ruff check .
ruff format --check .
```

## Estructura del proyecto

```
gestor-tareas/
├── src/
│   └── gestor_tareas/
│       ├── __init__.py    # Versión y exports del paquete
│       ├── modelos.py     # Dataclass Tarea y enum Prioridad
│       ├── almacen.py     # Persistencia JSON (AlmacenJSON)
│       ├── servicio.py    # Lógica de negocio pura (sin E/S)
│       └── cli.py         # Interfaz de línea de comandos
├── tests/
│   ├── test_modelos.py
│   ├── test_servicio.py
│   ├── test_almacen.py
│   └── test_cli.py
├── .github/
│   └── workflows/
│       └── ci.yml         # Lint, formato y tests en Python 3.10–3.13
├── pyproject.toml
├── CHANGELOG.md
├── LICENSE
└── README.md
```

## Licencia

Este proyecto se distribuye bajo la licencia [MIT](LICENSE).
