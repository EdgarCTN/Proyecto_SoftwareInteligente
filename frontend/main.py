"""Arranque y navegación del frontend."""
import streamlit as st

from styles.tema import CSS
from views import inicio, prediccion

st.set_page_config(page_title="EcoResiduos IA", page_icon=":material/recycling:", layout="wide")
st.html(CSS)

paginas = [
    st.Page(inicio.mostrar, title="Inicio", icon=":material/home:", default=True),
    st.Page(prediccion.mostrar, title="Predicción", url_path="prediccion", icon=":material/query_stats:"),
]
st.navigation(paginas, position="top").run()
