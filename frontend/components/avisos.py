"""Avisos de error y de pantalla sin datos."""
import streamlit as st


def aviso_error(mensaje: str) -> None:
    st.error(mensaje, icon=":material/cloud_off:")
    # Al pulsarlo Streamlit vuelve a ejecutar la pantalla y repite la petición
    st.button("Reintentar")


def aviso_sin_datos(mensaje: str) -> None:
    st.info(mensaje, icon=":material/inbox:")
