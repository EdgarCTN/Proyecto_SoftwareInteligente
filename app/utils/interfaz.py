"""Elementos de interfaz compartidos por la página principal y los módulos."""
from html import escape


def etiqueta_pestana(titulo, icono=None):
    """Etiqueta de pestaña con icono Material opcional (nombre en snake_case)."""
    return f":material/{icono}: {titulo}" if icono else titulo


def insignia_estado(listo):
    """Insignia del estado de los archivos de un módulo."""
    return ":green-badge[Disponible]" if listo else ":orange-badge[Incompleto]"


def banner(nombre, subtitulo, pie, etiquetas):
    """HTML de la cabecera verde de la app. Streamlit no trae un componente equivalente; todo el texto se escapa."""
    chips = "".join(
        '<span style="display:inline-block;background:rgba(255,255,255,0.18);border-radius:999px;'
        f'padding:0.15rem 0.8rem;margin:0.7rem 0.5rem 0 0;font-size:0.82rem;">{escape(e)}</span>' for e in etiquetas)
    return ('<div style="background:linear-gradient(135deg,#1f6f5c 0%,#27806a 100%);border-radius:0.75rem;'
            'padding:1.5rem 1.7rem;color:#ffffff;">'
            f'<div style="font-size:2.1rem;font-weight:700;line-height:1.2;">{escape(nombre)}</div>'
            f'<div style="font-size:1.05rem;margin-top:0.35rem;">{escape(subtitulo)}</div>'
            f'<div style="font-size:0.85rem;margin-top:0.2rem;opacity:0.9;">{escape(pie)}</div>'
            f'<div>{chips}</div></div>')
