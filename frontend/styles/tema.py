"""Colores y CSS comunes. Cada módulo tiene un color, como los contenedores de reciclaje."""

VERDE = "#1f6f5c"
COLOR_MODULO = {
    "prediccion": "#2e7d32",
    "imagenes": "#1565c0",
    "series": "#f9a825",
    "clustering": "#8d6e63",
    "resumen": "#c62828",
}

CSS = """
<style>
.block-container { max-width: 68rem; padding-top: 4rem; }
.encabezado { margin-bottom: 1.5rem; }
.encabezado h1 { font-size: 2.2rem; line-height: 1.2; padding: 0 0 0.4rem 0; }
.encabezado p { font-size: 1.05rem; max-width: 42rem; margin: 0; opacity: 0.85; }
.franja { display: flex; gap: 4px; height: 6px; margin-top: 1.1rem; }
.franja span { flex: 1; border-radius: 3px; }
.marca { width: 2.5rem; height: 6px; border-radius: 3px; }
</style>
"""
