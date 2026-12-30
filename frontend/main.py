"""Arranque y navegación del frontend."""
import streamlit as st

from styles.tema import CSS
from views import clustering, historial, imagenes, inicio, prediccion, resumen, series

st.set_page_config(page_title="EcoResiduos IA", page_icon=":material/recycling:", layout="wide")
st.html(CSS)

paginas = [
    st.Page(inicio.mostrar, title="Inicio", icon=":material/home:", default=True),
    st.Page(prediccion.mostrar, title="Predicción", url_path="prediccion", icon=":material/query_stats:"),
    st.Page(imagenes.mostrar, title="Imágenes", url_path="imagenes", icon=":material/photo_camera:"),
    st.Page(series.mostrar, title="Series", url_path="series", icon=":material/timeline:"),
    st.Page(clustering.mostrar, title="Clustering", url_path="clustering", icon=":material/scatter_plot:"),
    st.Page(resumen.mostrar, title="Resumen", url_path="resumen", icon=":material/summarize:"),
    st.Page(historial.mostrar, title="Historial", url_path="historial", icon=":material/history:"),
]
st.navigation(paginas, position="top").run()
