"""Pantalla para entrar o crear una cuenta."""
import re

import streamlit as st

from services import api
from styles.tema import COLOR_MODULO

MODULOS = {
    "prediccion": ("Predicción", "Cuánto residuo genera un país por habitante."),
    "imagenes": ("Imágenes", "Qué material aparece en la foto de un residuo."),
    "series": ("Series", "Toneladas esperadas en los próximos meses."),
    "clustering": ("Clustering", "Qué países se parecen en sus residuos."),
    "resumen": ("Resumen", "Las ideas principales de un texto largo."),
}

# Misma regla que valida la API
USUARIO_VALIDO = re.compile(r"[a-z0-9_]{3,30}")
REGLA = "De 3 a 30 letras sin tilde, números o guion bajo. Sin @ ni espacios."


def _enviar(accion, nombre: str, clave: str) -> None:
    if not nombre.strip() or not clave:
        st.warning("Escribe tu usuario y tu contraseña.")
        return
    try:
        with st.spinner("Comprobando..."):
            datos = accion(nombre, clave)
    except api.ErrorAPI as error:
        st.error(str(error))
        return
    st.session_state.pop("aviso_sesion", None)
    st.session_state["token"] = datos["token"]
    st.session_state["usuario"] = datos["nombre"]
    st.rerun()


def _portada() -> None:
    filas = "".join(f'<li style="border-color:{COLOR_MODULO[id_]}"><strong>{titulo}</strong>'
                    f"<span>{texto}</span></li>" for id_, (titulo, texto) in MODULOS.items())
    st.html('<div class="portada"><h1>EcoResiduos IA</h1>'
            f"<p>Cinco modelos para entender y gestionar los residuos urbanos.</p><ul>{filas}</ul></div>")


def mostrar() -> None:
    portada, formulario = st.columns([1, 1], gap="large", vertical_alignment="center")
    with portada:
        _portada()
    with formulario:
        if aviso := st.session_state.get("aviso_sesion"):
            st.info(aviso)
        entrar, crear = st.tabs(["Entrar", "Crear cuenta"])
        with entrar, st.form("entrar"):
            nombre = st.text_input("Usuario", key="entrar_nombre")
            clave = st.text_input("Contraseña", type="password", key="entrar_clave")
            if st.form_submit_button("Entrar", type="primary", width="stretch"):
                _enviar(api.iniciar_sesion, nombre, clave)
        with crear, st.form("crear"):
            nombre = st.text_input("Usuario", key="crear_nombre")
            st.caption(REGLA)
            clave = st.text_input("Contraseña", type="password", key="crear_clave",
                                  placeholder="Mínimo 8 caracteres")
            repetida = st.text_input("Repite la contraseña", type="password", key="crear_repetida")
            if st.form_submit_button("Crear cuenta", type="primary", width="stretch"):
                if not USUARIO_VALIDO.fullmatch(nombre.strip().lower()):
                    st.warning(f"Ese usuario no es válido. {REGLA}")
                elif not 8 <= len(clave) <= 128:
                    st.warning("La contraseña debe tener entre 8 y 128 caracteres.")
                elif clave != repetida:
                    st.warning("Las contraseñas no coinciden.")
                else:
                    _enviar(api.registrar, nombre, clave)
