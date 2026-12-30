"""Arranque y navegación del frontend."""
import streamlit as st

from styles.tema import CSS
from views import acceso, clustering, historial, imagenes, inicio, prediccion, resumen, series

st.set_page_config(page_title="EcoResiduos IA", page_icon=":material/recycling:", layout="wide")
st.html(CSS)

# Sin token solo existe la pantalla de acceso
if "token" not in st.session_state:
    st.navigation([st.Page(acceso.mostrar, title="Acceso")], position="hidden").run()
    st.stop()

paginas = [
    st.Page(inicio.mostrar, title="Inicio", icon=":material/home:", default=True),
    st.Page(prediccion.mostrar, title="Predicción", url_path="prediccion", icon=":material/query_stats:"),
    st.Page(imagenes.mostrar, title="Imágenes", url_path="imagenes", icon=":material/photo_camera:"),
    st.Page(series.mostrar, title="Series", url_path="series", icon=":material/timeline:"),
    st.Page(clustering.mostrar, title="Clustering", url_path="clustering", icon=":material/scatter_plot:"),
    st.Page(resumen.mostrar, title="Resumen", url_path="resumen", icon=":material/summarize:"),
    st.Page(historial.mostrar, title="Historial", url_path="historial", icon=":material/history:"),
]
pagina = st.navigation(paginas, position="top")
with st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
    st.caption(f"Sesión de {st.session_state.get('usuario', '')}", width="content")
    # Se borra todo para que otra persona no vea lo que quedó escrito
    st.button("Cerrar sesión", icon=":material/logout:", on_click=st.session_state.clear)
pagina.run()
