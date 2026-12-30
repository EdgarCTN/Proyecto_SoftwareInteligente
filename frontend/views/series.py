"""Pantalla de series temporales."""
import csv
import io

import streamlit as st

from components import graficos
from components.avisos import aviso_error, aviso_sin_datos
from components.encabezado import encabezado
from services import api


def _miles(x: float) -> str:
    return f"{x:,.0f}".replace(",", " ")


def _etiqueta(series: dict):
    return lambda sid: f"{sid} · {series[sid]['nombre']}"


def _csv(filas: list[dict]) -> str:
    salida = io.StringIO()
    escritor = csv.DictWriter(salida, fieldnames=list(filas[0]))
    escritor.writeheader()
    escritor.writerows(filas)
    return salida.getvalue()


def _pronostico(info: dict) -> None:
    series = info["meta"]["series"]
    controles, salida = st.columns([1, 3], gap="medium")
    with controles, st.container(border=True):
        sid = st.radio("Serie", list(series), format_func=_etiqueta(series))
        meses = st.slider("Meses a pronosticar", 1, 12, 12)
        historico = st.selectbox("Histórico a mostrar", [36, 60, 120, 0], index=1,
                                 format_func=lambda v: f"Últimos {v // 12} años" if v else "Todo")
    ms = series[sid]
    with salida:
        try:
            with st.spinner("Calculando el pronóstico..."):
                r = api.pronostico(sid, meses, historico)
        except api.ErrorAPI as error:
            aviso_error(str(error))
            return
        if not r["puntos"]:
            aviso_sin_datos("No hay pronóstico para esta serie.")
            return
        graficos.pronostico(r["historico"], r["puntos"], ms["nombre"])
    nombre = info["nombres"].get(ms["ganador"], ms["ganador"])
    m = ms["metricas_test"]
    for col, (titulo, valor) in zip(st.columns(4), [
            ("Modelo elegido", nombre.split(" (")[0]), ("RMSE en prueba (t/mes)", _miles(m["RMSE"])),
            ("MAE en prueba (t/mes)", _miles(m["MAE"])), ("MAPE en prueba", f"{m['MAPE']:.1f} %")],
            strict=True):
        col.metric(titulo, valor, border=True)
    if r["origen"] == "csv":
        st.warning("No se pudo usar el modelo guardado; se muestra la tabla que dejó el entrenamiento.")
    if not ms["intervalo"]:
        st.info(f"«{nombre}» es un modelo simple y no calcula intervalo. "
                "Ningún modelo más complejo lo superó en la validación de esta serie.")
    if ms["convergio"] is False:
        st.warning("El ajuste de este modelo no terminó de converger; trata el resultado con más cautela.")
    st.caption("Supuestos: no hay otra pandemia y el programa de orgánicos sigue como en el último dato. "
               "Es una sola ciudad: no generalizar a otras.")
    filas = [{"Fecha": p["fecha"], "Pronóstico (t/mes)": round(p["pronostico"]),
              "Límite inferior 95 %": "" if p["inferior"] is None else round(p["inferior"]),
              "Límite superior 95 %": "" if p["superior"] is None else round(p["superior"])}
             for p in r["puntos"]]
    with st.expander("Tabla del pronóstico"):
        st.table(filas)
        st.download_button("Descargar CSV", _csv(filas).encode("utf-8"), f"pronostico_{sid}_{meses}m.csv",
                           "text/csv")
    with st.expander("¿Qué tan fiable es este pronóstico?", expanded=True):
        for frase in r["comparacion"]:
            st.write(frase)


def _modelos(info: dict) -> None:
    meta, nombres = info["meta"], info["nombres"]
    sid = st.selectbox("Serie", list(meta["series"]), format_func=_etiqueta(meta["series"]), key="serie_info")
    ms = meta["series"][sid]
    st.write(f"Periodo: {ms['inicio']} a {ms['fin']} ({ms['n_meses']} meses). Elegido: "
             f"{nombres.get(ms['ganador'], ms['ganador'])}, por el menor RMSE de validación "
             "(con empate del 2 % o menos, el más simple). Métricas en toneladas por mes.")
    st.dataframe([{"Modelo": nombres.get(k, k), **v} for k, v in ms["tabla_modelos"].items()],
                 hide_index=True)
    adf = ms.get("adf_p_valor")
    if adf:
        st.caption(f"Prueba ADF (p-valor): serie {adf['serie']:.3f}; con 1 diferencia {adf['dif_1']:.2g}; "
                   f"con diferencias 1 y 12 {adf['dif_1_y_12']:.2g}.")
    for nombre, pie in ((sid, "Tendencia y estacionalidad"), ("comparacion", "Errores por modelo")):
        try:
            st.image(api.figura_series(nombre), caption=pie)
        except api.ErrorAPI:
            st.caption(f"{pie}: figura no disponible.")
    st.caption(f"Datos: {meta['dataset']}. {meta['notas']}")


def mostrar() -> None:
    encabezado("Series temporales",
               "Pronostica las toneladas mensuales de residuos de la ciudad de Nueva York.")
    try:
        with st.spinner("Cargando..."):
            info = api.modelo_series()
    except api.ErrorAPI as error:
        aviso_error(str(error))
        return
    pronostico, modelos = st.tabs(["Pronóstico", "Modelos y datos"])
    with pronostico:
        _pronostico(info)
    with modelos:
        _modelos(info)
    st.caption(info["aviso"])
