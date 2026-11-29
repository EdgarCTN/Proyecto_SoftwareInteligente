"""Elementos de interfaz compartidos por la página principal y los módulos."""

_EJECUCION = {
    "ok": ":green-badge[Correcto]",
    "construccion": ":gray-badge[En construcción]",
    "error": ":red-badge[Con error]",
}


def etiqueta_pestana(titulo, icono=None):
    """Etiqueta de pestaña con icono Material opcional (nombre en snake_case)."""
    return f":material/{icono}: {titulo}" if icono else titulo


def insignia_estado(listo):
    """Insignia del estado de los archivos de un módulo."""
    return ":green-badge[Disponible]" if listo else ":orange-badge[Incompleto]"


def insignia_ejecucion(estado):
    """Insignia del resultado de ejecutar un módulo: ok, construccion o error."""
    return _EJECUCION[estado]
