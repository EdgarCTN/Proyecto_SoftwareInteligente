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
ETIQUETAS = {
    "gdp": "PIB", "poblacion": "Población", "region_id": "Región", "grupo_ingreso": "Ingreso",
    "estimacion": "kg/hab/día", "total_t_anio": "Toneladas al año", "archivo": "Archivo", "clase": "Clase",
    "confianza": "Confianza", "serie": "Serie", "meses": "Meses", "hasta": "Hasta",
    "pronostico": "Toneladas al mes", "pais": "País", "cluster": "Clúster", "metodo": "Método",
    "oraciones": "Oraciones", "palabras_original": "Palabras del original",
    "palabras_resumen": "Palabras del resumen", "gpc_kg_hab_dia": "kg/hab/día",
    "comp_food_organic_waste_pct": "Orgánico %", "comp_paper_cardboard_pct": "Papel y cartón %",
    "comp_plastic_pct": "Plástico %", "comp_glass_pct": "Vidrio %", "comp_metal_pct": "Metal %",
    "comp_other_pct": "Otros %",
}


def _fecha(iso: str) -> str:
    # La base guarda en UTC; se muestra en la hora del navegador
    zona = ZoneInfo(st.context.timezone or "UTC")
    return datetime.fromisoformat(iso).astimezone(zona).strftime("%d/%m/%Y %H:%M")


def _valor(clave: str, valor) -> str:
    if clave == "confianza":
        return f"{valor:.0%}"
    if isinstance(valor, int | float) and clave != "cluster":
        if abs(valor) >= 1000 or valor == int(valor):
            return f"{valor:,.0f}".replace(",", " ")
        return f"{valor:.3f}"
    return str(valor)


def _texto(datos: dict) -> str:
    return ", ".join(f"{ETIQUETAS.get(clave, clave)}: {_valor(clave, valor)}"
                     for clave, valor in datos.items()
                     if clave not in ("sha256", "huella") and valor is not None)


def mostrar() -> None:
    encabezado("Historial", "Los análisis que se han hecho, del más reciente al más antiguo.")
    modulo = st.selectbox("Módulo", list(MODULOS), format_func=MODULOS.get)
    # La clave depende del filtro: al cambiarlo se vuelve a la página 1
    clave = f"pagina_{modulo}"
    pagina = st.session_state.get(clave, 1)
    try:
        with st.spinner("Cargando el historial..."):
            datos = api.listar_historial(modulo, (pagina - 1) * POR_PAGINA)
    except api.ErrorAPI as error:
        aviso_error(str(error))
        return
    total = datos["total"]
    paginas = max(1, -(-total // POR_PAGINA))
    # Si se borró lo último de una página, se retrocede
    if pagina > paginas:
        st.session_state[clave] = paginas
        st.rerun()
    if not datos["elementos"]:
        aviso_sin_datos("Todavía no hay análisis guardados. Usa un módulo y aparecerá aquí.")
        return

    st.caption("1 registro" if total == 1 else f"{total} registros")
    # st.table ajusta el texto a varias líneas, así no se corta
    st.table([{"N.º": e["id"], "Fecha": _fecha(e["creado"]), "Módulo": MODULOS[e["modulo"]],
               "Entrada": _texto(e["entrada"]), "Resultado": _texto(e["resultado"])}
              for e in datos["elementos"]], hide_index=True)
    if paginas > 1:
        st.number_input(f"Página (de {paginas})", 1, paginas, key=clave)

    with st.expander("Borrar un registro"):
        elegido = st.selectbox("Número", [e["id"] for e in datos["elementos"]])
        if st.button("Borrar"):
            try:
                api.borrar_registro(elegido)
            except api.ErrorAPI as error:
                st.error(str(error))
                return
            st.rerun()
