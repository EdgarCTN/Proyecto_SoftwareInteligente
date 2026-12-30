"""Pantalla de resumen de textos."""
import streamlit as st

from components import graficos
from components.avisos import aviso_error
from components.encabezado import encabezado
from services import api

MAX_BYTES_ARCHIVO = 1_000_000
METODOS = {"extractivo": "Extractivo (TextRank): copia las oraciones más importantes",
           "abstractivo": "Abstractivo (mT5 XL-Sum): reescribe con un modelo"}


def _decodificar(datos: bytes) -> str:
    for codificacion in ("utf-8-sig", "cp1252"):
        try:
            return datos.decode(codificacion)
        except UnicodeDecodeError:
            continue
    return datos.decode("latin-1", errors="replace")


def _resumir(info: dict) -> None:
    st.write("Pega un texto en español o sube un `.txt`. El resumen ayuda a leer más rápido; "
             "no reemplaza leer el documento.")

    def cargar_ejemplo():
        st.session_state["texto_entrada"] = info["ejemplo"]

    st.button("Usar un texto de ejemplo", on_click=cargar_ejemplo)
    pegado = st.text_area("Texto a resumir", key="texto_entrada", height=240, max_chars=300_000)
    archivo = st.file_uploader("O sube un .txt (máx. 1 MB)", type=["txt"])
    subido = ""
    if archivo is not None:
        if archivo.size > MAX_BYTES_ARCHIVO:
            st.error("El archivo pesa más de 1 MB.")
        else:
            subido = _decodificar(archivo.getvalue())
            st.caption("Se usa el archivo subido; quítalo para usar el texto pegado.")
    texto = subido or pegado

    opciones = ["extractivo"] if info["faltan"] else list(METODOS)
    metodo = st.radio("Método", opciones, format_func=METODOS.get)
    oraciones = 3
    if info["faltan"]:
        st.caption("El método abstractivo es opcional y no está instalado. Ver docs/docker.md.")
    if metodo == "abstractivo":
        st.warning("El modelo puede inventar o alterar datos: compáralo con el original. La primera vez "
                   "descarga unos 2.3 GB y sin GPU puede tardar varios minutos.")
    else:
        oraciones = st.slider("Oraciones del resumen", 1, 8, 3)

    if not st.button("Resumir", type="primary"):
        return
    if not texto.strip():
        st.warning("Escribe, pega o sube un texto.")
        return
    try:
        with st.spinner("Generando el resumen..."):
            r = api.resumir(texto, metodo, oraciones)
    except api.ErrorAPI as error:
        aviso_error(str(error))
        return
    for aviso in r["avisos"]:
        st.warning(aviso)
    with st.container(border=True):
        st.subheader("Resumen", anchor=False)
        st.write(r["resumen"])
        a, b, c = st.columns(3)
        a.metric("Palabras del original", r["palabras_original"])
        b.metric("Palabras del resumen", r["palabras_resumen"])
        c.metric("Tiempo de resumen", f"{r['segundos']:.1f} s")
    if r["datos_no_respaldados"]:
        st.warning("Cifras o nombres que no aparecen en el original: "
                   + ", ".join(r["datos_no_respaldados"]) + ". Es una pista, no una verificación.")


def _evaluacion(meta: dict) -> None:
    filas = meta.get("evaluacion")
    if not filas:
        st.info("No hay evaluación guardada. El resumen funciona sin ella.")
        return
    st.caption(f"Ganador por la regla fijada: {meta['modelo']} · {meta['fecha']} · {meta['dataset']}")
    st.write(f"**Regla:** {meta.get('regla_seleccion', 'sin dato')}.")
    st.dataframe(filas, hide_index=True)
    principales = [f for f in filas if f["metodo"] in meta.get("metodos_principales", [])]
    if principales:
        metodos = list(dict.fromkeys(f["metodo"] for f in principales))
        fuentes = dict.fromkeys(f["fuente"] for f in principales)
        series = {fuente: [next((f["rougeL"] for f in principales
                                 if f["metodo"] == m and f["fuente"] == fuente), None) for m in metodos]
                  for fuente in fuentes}
        graficos.barras_grupo(metodos, series, "ROUGE-L de los métodos principales")
    for clave, b in meta.get("bootstrap_vs_lead", {}).items():
        lo, hi = b["ic95"]
        veredicto = "se distingue de cero" if b["excluye_cero"] else "NO se distingue de cero"
        st.markdown(f"- {clave.replace('|', ' · ')}: ΔROUGE-L = {b['dif_media']:+.4f} "
                    f"(IC 95 %: {lo:+.4f} a {hi:+.4f}); la diferencia {veredicto}.")
    with st.expander("Límites de esta evaluación"):
        st.write(meta.get("notas", ""))
        st.markdown(
            "- Las referencias son de una sola frase: compara los ROUGE entre sí, no con otros trabajos.\n"
            "- Las longitudes difieren entre métodos y ROUGE depende de la longitud.\n"
            "- Se evaluó con noticias (BBC y El País), no con documentos técnicos de residuos.\n"
            "- El abstractivo se entrenó con XL-Sum: MLSUM es la comparación más justa.\n"
            "- En 6 ejemplos revisados a mano, el abstractivo contradijo el texto en 2, afirmó cosas no "
            "respaldadas en otros 2 y copió la primera oración en 2.")


def mostrar() -> None:
    encabezado("Resumen de texto", "Resume textos largos sobre gestión de residuos.")
    try:
        with st.spinner("Cargando..."):
            info = api.modelo_resumen()
    except api.ErrorAPI as error:
        aviso_error(str(error))
        return
    resumir, evaluacion = st.tabs(["Resumir un texto", "Evaluación y límites"])
    with resumir:
        _resumir(info)
    with evaluacion:
        _evaluacion(info["meta"])
    st.caption(f"{info['aviso']} El texto no se guarda, solo cifras para el historial. "
               "TextRank: Mihalcea y Tarau (2004). Modelo abstractivo: csebuetnlp/mT5_multilingual_XLSum "
               "(cc-by-nc-sa-4.0 según su ficha; uso no comercial). Evaluación con XL-Sum y MLSUM.")
