AGENT_NAMES = ["Ubuntu", "Windows", "macOS", "Alpine"]

PRIORITY_OPTIONS = ["Alta", "Media", "Baja"]
PRIORITY_COLORS = {
    "Alta": "#ff6b57",
    "Media": "#ffcc66",
    "Baja": "#5ad1a4",
}

STATUS_COLORS = {
    "Libre": "#5ad1a4",
    "Ocupado": "#ffcc66",
    "Pendiente": "#4ea8de",
    "En ejecución": "#f77f00",
    "Éxito": "#2a9d8f",
    "Desplegado": "#2a9d8f",
    "Fallido": "#e63946",
    "Fallo": "#e63946",
    "Rollback": "#9b5de5",
    "Sistema": "#6c757d",
    "Activa": "#2a9d8f",
    "Revertida": "#9b5de5",
}

LOG_LEVEL_COLORS = {
    "INFO": "#4ea8de",
    "SUCCESS": "#2a9d8f",
    "WARN": "#ffb703",
    "ERROR": "#e63946",
}

DEFAULT_PIPELINE_STAGES = [
    ("Checkout", 1.00, 1),
    ("Instalar Dependencias", 0.95, 2),
    ("Linter", 0.88, 1),
    ("Pruebas Unitarias", 0.82, 2),
    ("Despliegue", 0.90, 1),
]

LOG_LEVEL_OPTIONS = ["Todos", "INFO", "SUCCESS", "WARN", "ERROR"]
LOG_STATUS_OPTIONS = [
    "Todos",
    "Pendiente",
    "En ejecución",
    "Éxito",
    "Desplegado",
    "Fallo",
    "Rollback",
    "Sistema",
]

MAX_VISIBLE_LOGS = 120
