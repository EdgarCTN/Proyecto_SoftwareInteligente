"""Pantalla de clasificación de fotos."""
from html import escape

import streamlit as st

from components import graficos
from components.avisos import aviso_error, aviso_sin_datos
from components.encabezado import encabezado
from services import api


@st.cache_data(show_spinner=False, max_entries=10)
def _clasificar(usuario: str, nombre: str, contenido: bytes) -> dict:
    # Así cambiar de esquema no vuelve a clasificar la misma foto.
    # El usuario va en la clave para que la caché no se comparta entre cuentas
    return api.clasificar(nombre, contenido)


def _contenedor(info: dict | None) -> None:
    if info is None:
        st.info("Este esquema no define contenedor para esa clase.")
        return
    texto = f"Contenedor sugerido: {info['color'].capitalize()} · {info['contenedor']}"
    st.html(f'<div style="border-left:14px solid {escape(info["hex"])};border-radius:6px;padding:10px 14px;'
            f'outline:1px solid #9e9e9e;font-weight:600">{escape(texto)}</div>')
    if info["nota"]:
        st.caption(info["nota"])
    origen = "la norma citada en el esquema" if info["origen"] == "norma" else "un criterio del proyecto"
    st.caption(f"Esta sugerencia sale de {origen}.")


def _resultado(r: dict, esquema: str) -> None:
    if r["confianza_baja"]:
        st.warning(f"Confianza baja: la mejor estimación es «{r['nombre']}» con {r['confianza']:.0%}. "
                   "No se sugiere contenedor. Prueba con un solo objeto, buena luz y fondo simple.")
    else:
        st.subheader(r["nombre"], anchor=False)
        st.metric("Confianza del modelo", f"{r['confianza']:.1%}")
    for p in r["probabilidades"][:3]:
        st.progress(p["probabilidad"], text=f"{p['nombre']}: {p['probabilidad']:.1%}")
    if r["peligro"]:
        tipo = "Residuo" if r["peligro"]["principal"] else "Posible residuo"
        st.error(f"{tipo} peligroso ({r['peligro']['nombre']}). No lo tires a la basura común. "
                 "Entrégalo en un punto de acopio autorizado.")
    if not r["confianza_baja"]:
        _contenedor(r["contenedores"].get(esquema))
    with st.expander("¿Qué tan fiable es este resultado?"):
        f = r["fiabilidad"]
        st.write("El modelo siempre elige una de sus 10 clases, aunque la foto no muestre un residuo. "
                 f"En la prueba, al predecir «{r['nombre']}» acertó el {f['precision']:.0%} y encontró el "
                 f"{f['recall']:.0%} de las imágenes de esa clase (n = {f['n']}).")
        if f["confundidas"]:
            st.write("Sus errores en esta clase eran sobre todo: "
                     + ", ".join(f"{c['nombre']} ({c['n']})" for c in f["confundidas"]) + ".")
        st.table([{"Clase": p["nombre"], "Probabilidad": f"{p['probabilidad']:.1%}"}
                  for p in r["probabilidades"]])


def _clasificador(info: dict) -> None:
    esquemas = {e["id"]: e for e in info["esquemas"]}
    entrada, salida = st.columns([1, 2], gap="medium")
    with entrada, st.container(border=True):
        esquema = st.radio("Esquema de colores de contenedores", list(esquemas),
                           index=list(esquemas).index(info["predeterminado"]),
                           format_func=lambda i: esquemas[i]["nombre"])
        st.caption(esquemas[esquema]["fuente"])
        st.info("Sube la foto de un solo residuo, sin personas ni datos personales. No se guarda.")
        archivo = st.file_uploader("Sube una foto (jpg o png)", type=["jpg", "jpeg", "png"])
    with salida:
        if archivo is None:
            aviso_sin_datos("Sube una foto para ver la clasificación.")
            return
        try:
            with st.spinner("Clasificando. La primera vez puede tardar un poco..."):
                r = _clasificar(st.session_state.get("usuario", ""), archivo.name, archivo.getvalue())
        except api.ErrorAPI as error:
            aviso_error(str(error))
            return
        foto, veredicto = st.columns(2)
        foto.image(archivo, caption="Foto subida")
        with veredicto:
            _resultado(r, esquema)


def _metricas(info: dict) -> None:
    meta, nombres = info["meta"], info["nombres"]
    m, ext = meta["metricas"], meta["prueba_externa"]
    st.caption(f"Modelo: {meta['modelo']} · Fecha: {meta['fecha']} · Datos: {meta['dataset']}. Partición "
               f"{meta['n_entrenamiento']} / {meta['n_validacion']} / {meta['n_prueba']}.")
    tarjetas = [("Exactitud DS3", "accuracy"), ("Macro-F1 DS3", "macro_f1"),
                ("Exactitud DS4", "accuracy_ds4"), ("Macro-F1 DS4", "macro_f1_ds4")]
    for col, (titulo, clave) in zip(st.columns(4), tarjetas, strict=True):
        col.metric(titulo, f"{m[clave]:.3f}", border=True)
    st.write(f"Con fotos de otro origen (DS4, {ext['n_ds4']} imágenes, 6 clases) la exactitud pasa de "
             f"{m['accuracy_test_6clases']:.1%} a {m['accuracy_ds4']:.1%}. Con tus fotos puede ser peor.")
    st.markdown(f"**Comparación de variantes** (elegida: {meta['ganador']}, por macro-F1 de validación)")
    st.table(meta["comparacion_variantes"])
    st.markdown("**Resultados por clase (prueba DS3)**")
    st.table([{"Clase": nombres.get(k, k), "Precisión": round(v["precision"], 3),
               "Recall": round(v["recall"], 3), "F1": round(v["f1-score"], 3), "Imágenes": int(v["support"])}
              for k, v in meta["por_clase_test"].items()])
    matrices = {"DS3 (10 clases)": (meta["matriz_confusion_test"], meta["clases"]),
                "DS4 (6 clases)": (ext["matriz_ds4"], ext["clases_comunes"])}
    valores, clases = matrices[st.radio("Prueba", list(matrices), horizontal=True)]
    graficos.matriz(valores, [nombres.get(c, c) for c in clases])
    st.caption(meta["notas"])


def mostrar() -> None:
    encabezado("Clasificación de imágenes",
               "Sube la foto de un residuo para estimar su tipo y a qué contenedor iría.")
    try:
        with st.spinner("Cargando..."):
            info = api.modelo_imagenes()
    except api.ErrorAPI as error:
        aviso_error(str(error))
        return
    clasificar, metricas = st.tabs(["Clasificar una foto", "Modelo y métricas"])
    with clasificar:
        _clasificador(info)
    with metricas:
        _metricas(info)
    st.caption(info["aviso"])
