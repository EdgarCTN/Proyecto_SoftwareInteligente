"""Pantalla de inicio: módulos y estado de sus archivos."""
import streamlit as st

from components.avisos import aviso_error, aviso_sin_datos
from components.encabezado import encabezado
from components.tarjetas import tarjeta_modulo
from services import api

POR_FILA = 3


def mostrar() -> None:
    encabezado("EcoResiduos IA",
               "Cinco modelos de inteligencia artificial para entender y gestionar los residuos urbanos.")
    try:
        with st.spinner("Consultando los módulos..."):
            modulos = api.listar_modulos()
    except api.ErrorAPI as error:
        aviso_error(str(error))
        return
    if not modulos:
        aviso_sin_datos("El servidor no tiene módulos registrados.")
        return

    for inicio in range(0, len(modulos), POR_FILA):
        for columna, modulo in zip(st.columns(POR_FILA, gap="medium"), modulos[inicio:inicio + POR_FILA],
                                   strict=False):
            with columna:
                tarjeta_modulo(modulo)
    st.caption("Los resultados son orientativos y no sustituyen la evaluación de un especialista. "
               "Las pantallas de cada módulo se irán añadiendo en las siguientes versiones.")
