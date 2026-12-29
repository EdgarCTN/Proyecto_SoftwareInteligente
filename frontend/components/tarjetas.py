"""Tarjeta de un módulo en la pantalla de inicio."""
import streamlit as st

from styles.tema import COLOR_MODULO, VERDE


def tarjeta_modulo(modulo: dict) -> None:
    color = COLOR_MODULO.get(modulo["id"], VERDE)
    with st.container(border=True, height="stretch"):
        st.html(f'<div class="marca" style="background:{color}" aria-hidden="true"></div>')
        st.subheader(modulo["titulo"], anchor=False)
        st.write(modulo["descripcion"])
        if modulo["disponible"]:
            st.badge("Modelo disponible", color="green")
        else:
            st.badge("Faltan archivos", color="orange")
            st.caption(", ".join(modulo["faltan"]))
