"""Pantalla del historial de análisis."""
from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

from components.avisos import aviso_error, aviso_sin_datos
from components.encabezado import encabezado
from services import api

MODULOS = {None: "Todos", "prediccion": "Predicción", "imagenes": "Imágenes", "series": "Series",
           "clustering": "Clustering", "resumen": "Resumen"}
POR_PAGINA = 20


def _fecha(iso: str) -> str:
    # La base guarda en UTC; se muestra en la hora del navegador
    zona = ZoneInfo(st.context.timezone or "UTC")
    return datetime.fromisoformat(iso).astimezone(zona).strftime("%d/%m/%Y %H:%M")


def _texto(datos: dict) -> str:
    return " · ".join(f"{clave}: {valor}" for clave, valor in datos.items()
                      if clave not in ("sha256", "huella") and valor is not None)


def mostrar() -> None:
    encabezado("Historial", "Los análisis que se han hecho, del más reciente al más antiguo.")
    modulo = st.selectbox("Módulo", list(MODULOS), format_func=MODULOS.get)
    # La clave depende del filtro: al cambiarlo se vuelve a la página 1
    pagina = st.number_input("Página", min_value=1, step=1, key=f"pagina_{modulo}")
    try:
        with st.spinner("Cargando el historial..."):
            datos = api.listar_historial(modulo, (pagina - 1) * POR_PAGINA)
    except api.ErrorAPI as error:
        aviso_error(str(error))
        return
    if not datos["elementos"]:
        aviso_sin_datos("No hay análisis en esta página." if datos["total"] else
                        "Todavía no hay análisis guardados. Usa un módulo y aparecerá aquí.")
        return

    st.caption(f"{datos['total']} registros, {POR_PAGINA} por página.")
    st.dataframe([{"N.º": e["id"], "Fecha": _fecha(e["creado"]), "Módulo": MODULOS[e["modulo"]],
                   "Entrada": _texto(e["entrada"]), "Resultado": _texto(e["resultado"])}
                  for e in datos["elementos"]], hide_index=True)

    with st.expander("Borrar un registro"):
        elegido = st.selectbox("Número", [e["id"] for e in datos["elementos"]])
        if st.button("Borrar"):
            try:
                api.borrar_registro(elegido)
            except api.ErrorAPI as error:
                st.error(str(error))
                return
            st.rerun()
