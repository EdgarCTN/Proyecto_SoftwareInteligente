"""Página de inicio: qué hace cada módulo y si sus archivos están presentes (sin cifras de resultados)."""
import streamlit as st

import config
from app.utils.diagnostico import revisar_todos
from app.utils.interfaz import etiqueta_pestana, insignia_estado

POR_FILA = 5

QUE_HACE = {
    "prediccion": "Estima la generación de residuos por persona y día de un país a partir de su PIB, población y región.",
    "series": "Pronostica las toneladas mensuales de residuos de la ciudad de Nueva York (datos de una sola ciudad).",
    "imagenes": "Reconoce el tipo de residuo en una foto y sugiere a qué contenedor iría.",
    "clustering": "Agrupa países según su perfil de generación y composición de residuos.",
    "resumen": "Resume textos largos (extractivo siempre; abstractivo opcional).",
}


def render():
    st.subheader("Cinco módulos de inteligencia artificial para residuos urbanos")
    st.write("Elige una pestaña para usar un módulo. Cada uno muestra sus métricas y sus limitaciones en la sección «Modelo y métricas».")

    revision = {r["id"]: r for r in revisar_todos()}
    for inicio in range(0, len(config.MODULOS), POR_FILA):
        grupo = config.MODULOS[inicio:inicio + POR_FILA]
        for columna, m in zip(st.columns(len(grupo), border=True), grupo):
            with columna:
                st.markdown(f"**{etiqueta_pestana(m['titulo'], m.get('icono'))}**")
                st.write(QUE_HACE.get(m["id"], ""))
                st.markdown(insignia_estado(revision[m["id"]]["listo"]))
    faltan = [f"`{f}`" for r in revision.values() for f in r["faltan"]]
    if faltan:
        st.warning("Archivos que faltan: " + ", ".join(faltan) + ". El resto de la aplicación sigue funcionando.")

    st.caption("Proyecto del curso Software Inteligente (UNMSM, 2026-2). Todas las métricas mostradas provienen de ejecuciones reales "
               "guardadas en `models/*_meta.json`; la app no entrena modelos.")
