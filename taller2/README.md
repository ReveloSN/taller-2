# Simulador de Pipeline CI/CD con Streamlit

Aplicación educativa en Python para simular un pipeline de Integración Continua y Despliegue Continuo (CI/CD), inspirada en herramientas como GitHub Actions o Jenkins. El proyecto fue diseñado para un taller universitario de Estructuras de Datos y muestra de forma explícita cómo se aplican varias estructuras en un flujo funcional, no solo visual.

## Objetivo

Simular cómo un equipo de desarrollo:

- crea jobs de integración y despliegue,
- los encola en orden FIFO,
- los asigna a un arreglo fijo de agentes de ejecución,
- recorre stages encadenados del pipeline,
- despliega versiones en producción,
- y ejecuta rollback sobre una stack de despliegues.

## Estructura del proyecto

```text
taller2/
|-- app.py
|-- README.md
|-- requirements.txt
|-- models/
|   |-- __init__.py
|   |-- agent.py
|   |-- deployment.py
|   |-- job.py
|   |-- log_entry.py
|   |-- pipeline_stage.py
|-- services/
|   |-- __init__.py
|   |-- bootstrap_service.py
|   |-- log_service.py
|   |-- pipeline_service.py
|   |-- simulation_service.py
|-- structures/
|   |-- __init__.py
|   |-- deployment_stack.py
|   |-- fixed_agent_array.py
|   |-- job_queue.py
|   |-- singly_linked_list.py
|-- tests/
|   |-- test_structures.py
|-- utils/
|   |-- __init__.py
|   |-- constants.py
|   |-- formatters.py
```

## Arquitectura propuesta

### 1. Capa de interfaz

- `app.py`
  - construye el panel técnico en Streamlit,
  - muestra agentes, cola, jobs en ejecución, stack de despliegues, logs y stages,
  - y expone los controles para crear jobs, avanzar la simulación y hacer rollback.

### 2. Capa de dominio

- `models/`
  - define las entidades principales del sistema:
  - agentes,
  - jobs,
  - logs,
  - stages del pipeline,
  - registros de despliegue.

### 3. Capa de estructuras de datos

- `structures/`
  - `fixed_agent_array.py`: arreglo fijo de 4 agentes.
  - `job_queue.py`: cola FIFO implementada manualmente con nodos.
  - `deployment_stack.py`: pila LIFO implementada manualmente con nodos.
  - `singly_linked_list.py`: lista simplemente enlazada para los stages del pipeline.

### 4. Capa de servicios

- `services/`
  - encapsula la lógica del simulador,
  - la ejecución de ticks,
  - la asignación automática de jobs,
  - la evaluación de stages,
  - el manejo del despliegue y rollback,
  - y la gestión de logs.

### 5. Capa de utilidades

- `utils/`
  - constantes del sistema,
  - configuración visual,
  - formatos de fecha,
  - y helpers para badges y textos seguros.

## Requisitos

- Python 3.10 o superior
- Streamlit

## Instalación

1. Crear un entorno virtual:

```bash
python -m venv .venv
```

2. Activar el entorno virtual:

En Windows:

```bash
.venv\Scripts\activate
```

En Linux/macOS:

```bash
source .venv/bin/activate
```

3. Instalar dependencias:

```bash
pip install -r requirements.txt
```

## Ejecución

Inicia la aplicación con:

```bash
python -m streamlit run app.py
```

Luego abre la URL local que Streamlit muestre en la terminal.

## Cómo se usan las estructuras de datos

### 1. Arreglo fijo

- Archivo: `structures/fixed_agent_array.py`
- Se crea un arreglo fijo de 4 agentes:
  - Ubuntu
  - Windows
  - macOS
  - Alpine
- El arreglo no cambia de tamaño durante la ejecución.
- Cada agente mantiene:
  - estado,
  - job actual,
  - métricas.

### 2. Cola FIFO

- Archivo: `structures/job_queue.py`
- Los jobs nuevos se agregan al final con `enqueue`.
- Cuando un agente queda libre, toma el primer job con `dequeue`.
- La interfaz muestra claramente el orden FIFO.

### 3. Stack LIFO

- Archivo: `structures/deployment_stack.py`
- Cada despliegue exitoso en producción se apila con `push`.
- El rollback de emergencia usa `pop` para retirar la versión actual.
- La siguiente versión del tope queda restaurada como producción activa.

### 4. Lista nativa de Python

- Archivo: `services/log_service.py`
- Los logs se guardan en una lista dinámica de `LogEntry`.
- Cada evento del sistema se agrega al final.
- La UI permite:
  - búsqueda por texto,
  - filtro por nivel,
  - filtro por estado.

### 5. Lista simplemente enlazada

- Archivo: `structures/singly_linked_list.py`
- Los stages del pipeline se modelan con nodos enlazados manualmente.
- Flujo por defecto:
  - Checkout
  - Instalar Dependencias
  - Linter
  - Pruebas Unitarias
  - Despliegue
- Un nodo solo puede avanzar al siguiente si el stage actual termina con éxito.

## Comportamiento del simulador

- El usuario crea jobs con:
  - nombre,
  - rama,
  - versión,
  - prioridad visual,
  - responsable.
- Los jobs entran a la cola.
- En cada tick:
  - el sistema revisa agentes libres,
  - asigna jobs pendientes,
  - y avanza los jobs en ejecución.
- Cada stage puede fallar o salir bien con una probabilidad controlada.
- Si el stage final de despliegue termina con éxito:
  - la versión se apila en producción.
- Si el usuario pulsa rollback:
  - la versión activa se desapila,
  - y se restaura la anterior.

## Datos de ejemplo precargados

La app inicia con:

- una stack inicial de producción con versiones `v1.0.0` y `v1.0.1`,
- tres jobs de ejemplo esperando en la cola,
- logs iniciales del sistema.

## Pruebas unitarias básicas

Se incluyen pruebas para:

- cola FIFO,
- stack LIFO,
- lista enlazada de stages,
- validación del arreglo fijo de agentes.

Ejecuta las pruebas con:

```bash
python -m unittest discover -s tests -v
```

## Decisiones de diseño

- La prioridad del job es visual y no modifica el orden FIFO, para no romper la lógica de la cola.
- La simulación usa ticks para hacer visible el progreso por stages y los logs en tiempo real.
- El pipeline tiene reglas simples y probabilidades ajustables para que el taller sea demostrable.
- Se evitó sobreingeniería para mantener el código claro y fácil de defender en clase.
