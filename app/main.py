"""EcoResiduos IA: interfaz Streamlit con una pestaña de inicio y una por módulo.
Ejecutar desde la raíz del proyecto: streamlit run app/main.py"""
import importlib
import sys
import time
import traceback
from pathlib import Path

# Permite importar config y app sin importar desde dónde se lance
RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import streamlit as st  # noqa: E402

import config  # noqa: E402
from app.utils.diagnostico import revisar_todos  # noqa: E402
from app.utils.interfaz import etiqueta_pestana, insignia_ejecucion, insignia_estado  # noqa: E402

st.set_page_config(page_title=config.NOMBRE_PROYECTO, page_icon=":material/recycling:", layout="wide")

INICIO = {"titulo": "Inicio", "modulo": "inicio", "icono": "home"}


def mostrar_modulo(nombre):
    """Carga app/modules/<nombre>.py y ejecuta render(); un fallo no tumba el resto de la app.
    Devuelve {'estado': 'ok'|'construccion'|'error', 'segundos': float, 'detalle': str}."""
    t0 = time.perf_counter()
    ruta_modulo = f"app.modules.{nombre}"
    estado, detalle = "ok", ""
    try:
        modulo = importlib.import_module(ruta_modulo)
    except ModuleNotFoundError as e:
        if e.name == ruta_modulo:
            estado = "construccion"
            st.info("Módulo en construcción.", icon=":material/construction:")
        else:
            estado, detalle = "error", f"Falta la librería «{e.name}»."
            st.error(f"Falta la librería «{e.name}». Instálala con: pip install -r requirements.txt",
                     icon=":material/error:")
    except Exception as e:  # noqa: BLE001  (error de sintaxis o de importación dentro del módulo)
        estado, detalle = "error", f"No se pudo cargar el módulo: {e}"
        st.error(detalle, icon=":material/error:")
        with st.expander("Detalle técnico del error"):
            st.code(traceback.format_exc())
    else:
        try:
            modulo.render()
        except Exception as e:  # noqa: BLE001
            estado, detalle = "error", f"El módulo falló: {e}"
            st.error(detalle, icon=":material/error:")
            st.caption("El resto de la aplicación sigue funcionando.")
            with st.expander("Detalle técnico del error"):
                st.code(traceback.format_exc())
    return {"estado": estado, "segundos": time.perf_counter() - t0, "detalle": detalle}


st.title(config.NOMBRE_PROYECTO)
st.caption("Gestión inteligente de residuos urbanos · Software Inteligente (UNMSM, 2026-2)")

with st.sidebar:
    st.subheader("Módulos")
    try:
        for r in revisar_todos():
            st.markdown(f"**{r['titulo']}** {insignia_estado(r['listo'])}")
            if r["faltan"]:
                st.caption("Faltan: " + ", ".join(r["faltan"]))
    except Exception as e:  # noqa: BLE001
        st.caption(f"No se pudo revisar el estado de los módulos: {e}")
    st.caption("Disponible significa que los archivos del módulo están presentes; no prueba que funcione.")
    with st.expander("Aviso de uso responsable", icon=":material/info:"):
        st.write(config.AVISO_USO)

paginas = [INICIO, *config.MODULOS]
resultados = {}
for pestana, pagina in zip(st.tabs([etiqueta_pestana(p["titulo"], p.get("icono")) for p in paginas]), paginas):
    with pestana:
        resultados[pagina["titulo"]] = mostrar_modulo(pagina["modulo"])

with st.sidebar, st.expander("Diagnóstico técnico", icon=":material/speed:"):
    st.caption("Tiempo de esta ejecución de la página. Todas las pestañas se ejecutan en cada interacción; "
               "los modelos y datos se cargan una sola vez gracias a la caché.")
    for titulo, r in resultados.items():
        st.markdown(f"{titulo}: {insignia_ejecucion(r['estado'])} {r['segundos']:.2f} s")
        if r["detalle"]:
            st.caption(r["detalle"])
