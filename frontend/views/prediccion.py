"""Pantalla de predicción: simulador, países y métricas."""
import streamlit as st

from components import graficos
from components.avisos import aviso_error, aviso_sin_datos
from components.encabezado import encabezado
from services import api

INGRESO = {"HIC": "ingreso alto", "UMC": "ingreso medio-alto", "LMC": "ingreso medio-bajo",
           "LIC": "ingreso bajo"}


def _simulador(meta: dict) -> None:
    rangos = meta["rangos_variables"]
    entrada, salida = st.columns([1, 2], gap="medium")
    with entrada, st.container(border=True):
        gdp = st.number_input("PIB (en las unidades del dataset)", min_value=0.0, step=500.0, format="%.0f",
                              value=float(round(rangos["gdp"]["mediana"])),
                              help="Parece un PIB per cápita; falta confirmarlo en la fuente.")
        poblacion = st.number_input("Población (habitantes)", min_value=1000, step=100000,
                                    value=int(rangos["poblacion"]["mediana"]))
        region = st.selectbox("Región (código del Banco Mundial)", meta["categorias"]["region_id"])
        grupo = st.selectbox("Grupo de ingreso para comparar", [None, *INGRESO],
                             format_func=lambda g: f"{g}, {INGRESO[g]}" if g else "No comparar")
    with salida:
        try:
            with st.spinner("Calculando..."):
                r = api.estimar({"gdp": gdp, "poblacion": poblacion, "region_id": region,
                                 "grupo_ingreso": grupo})
        except api.ErrorAPI as error:
            aviso_error(str(error))
            return
        valor, rmse = r["estimacion"], r["error_tipico"]
        for aviso in r["avisos"]:
            (st.warning if aviso["nivel"] == "warning" else st.info)(aviso["texto"])
        a, b = st.columns(2)
        a.metric("Per cápita (kg/hab/día)", f"{valor:.2f}", border=True)
        b.metric("Banda orientativa", f"{max(valor - rmse, 0):.2f} a {valor + rmse:.2f}", border=True,
                 help="Estimación más o menos el RMSE de prueba. No es un intervalo de confianza.")
        st.metric("Total nacional equivalente (t/año)", f"{r['total_t_anio']:,.0f}".replace(",", " "),
                  border=True)
        if r["valor_negativo"]:
            st.caption("El modelo calculó un valor negativo; se muestra 0.")
    refs = r["referencias"]
    graficos.comparacion(["Estimación", *[f"{x['nombre']} (n = {x['n']})" for x in refs]],
                         [valor, *[x["media"] for x in refs]], [rmse, *[0] * len(refs)],
                         "Comparación con los promedios")
    for ref in refs:
        if ref["n"] < 5:
            st.caption(f"{ref['nombre']} tiene solo {ref['n']} países: es poco representativo.")
    graficos.curva_pib(r["curva"], rmse, gdp, valor)
    st.caption("Es una asociación entre países, no una causa.")


def _paises() -> None:
    try:
        paises = api.listar_paises()
        if not paises:
            aviso_sin_datos("No hay países cargados.")
            return
        nombres = {p["iso3c"]: p["nombre"] for p in paises}
        codigo = st.selectbox("País o territorio", list(nombres), format_func=nombres.get)
        r = api.detalle_pais(codigo)
    except api.ErrorAPI as error:
        aviso_error(str(error))
        return
    st.info("Ajuste dentro de la muestra: el modelo final se reentrenó con todos los países, "
            "así que esta comparación no es una validación.")
    if r["extremo"]:
        st.warning("Este país está entre los 5 con mayor generación per cápita del dataset.")
    a, b, c = st.columns(3)
    a.metric("Real, derivado (kg/hab/día)", "sin dato" if r["real"] is None else f"{r['real']:.2f}",
             border=True)
    b.metric("Ajuste del modelo (kg/hab/día)", f"{r['ajuste']:.2f}", border=True)
    c.metric("Diferencia", "sin dato" if r["diferencia"] is None else f"{r['diferencia']:+.2f}", border=True)
    for ref in r["referencias"]:
        st.caption(f"{ref['nombre']}: {ref['media']:.2f} (n = {ref['n']})")


def _metricas(meta: dict) -> None:
    st.subheader(meta["modelo"], anchor=False)
    st.caption(f"Entrenado con {meta['n_entrenamiento']} países y probado con {meta['n_prueba']}. "
               f"Variables: {', '.join(meta['features'])}. Parámetros: {meta['parametros']}. "
               f"Fecha: {meta['fecha']}.")
    base = meta["baseline"]["metricas_prueba"]
    st.table([{"Métrica": k, "Modelo": round(v, 3), "Baseline (promedio por ingreso)": round(base[k], 3)}
              for k, v in meta["metricas"].items()])
    cv = meta["metricas_cv"]
    st.caption(f"Validación cruzada 5×3: RMSE {cv['RMSE_cv']:.3f} ± {cv['RMSE_cv_std']:.3f}.")
    st.markdown("**Prueba sin los 5 países extremos**")
    st.table([{"Caso": caso.replace("_", " "), **{k: round(v, 3) for k, v in m.items()}}
              for caso, m in meta["metricas_sin_extremos"].items()])
    graficos.importancia(meta["importancia_permutacion"])
    for nombre, pie in (("comparacion", "Comparación de modelos (validación cruzada)"),
                        ("real-vs-predicho", "Real frente a predicho en la prueba")):
        try:
            st.image(api.figura_prediccion(nombre), caption=pie)
        except api.ErrorAPI:
            st.caption(f"{pie}: figura no disponible.")
    st.caption(f"Limitaciones: {meta['notas']}")


def mostrar() -> None:
    encabezado("Predicción de residuos por persona",
               "Estima cuántos kg de residuos genera al día un habitante de un país.")
    try:
        with st.spinner("Cargando el modelo..."):
            meta = api.modelo_prediccion()
    except api.ErrorAPI as error:
        aviso_error(str(error))
        return
    st.caption(f"Resultado orientativo, con un error típico de {meta['metricas']['RMSE']:.2f} kg/hab/día "
               f"(MAPE {meta['metricas']['MAPE']:.0f} %). Es un promedio nacional, no de una ciudad.")
    simulador, paises, metricas = st.tabs(["Simulador", "Países del dataset", "Modelo y métricas"])
    with simulador:
        _simulador(meta)
    with paises:
        _paises()
    with metricas:
        _metricas(meta)
    st.caption("Datos: Banco Mundial, What a Waste (nivel país, CC-BY-4.0 según su ficha). "
               "Herramienta académica; no sustituye la evaluación de un especialista.")
