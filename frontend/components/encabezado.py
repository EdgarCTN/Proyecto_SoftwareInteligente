"""Encabezado de cada pantalla."""
from html import escape

import streamlit as st

from styles.tema import COLOR_MODULO


def encabezado(titulo: str, descripcion: str) -> None:
    franja = "".join(f'<span style="background:{color}"></span>' for color in COLOR_MODULO.values())
    st.html(f'<div class="encabezado"><h1>{escape(titulo)}</h1><p>{escape(descripcion)}</p>'
            f'<div class="franja" aria-hidden="true">{franja}</div></div>')
