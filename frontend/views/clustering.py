"""Pantalla de clustering de países."""
import streamlit as st

from components import graficos
from components.avisos import aviso_error, aviso_sin_datos
from components.encabezado import encabezado
from services import api


def _explorar(info: dict, paises: list[dict]) -> dict | None:
    """Devuelve el país elegido para marcarlo en el mapa."""
    variables, etiquetas = info["variables"], info["etiquetas"]
    modo = st.radio("¿Qué quieres explorar?", ["País del dataset", "Perfil nuevo"], horizontal=True)
    entrada, salida = st.columns([1, 2], gap="medium")
    elegido, valores = None, {}
    with entrada, st.container(border=True):
        if modo == "País del dataset":
            por_codigo = {p["iso3c"]: p for p in paises}
            codigo = st.selectbox("País o territorio", list(por_codigo),
                                  format_func=lambda c: por_codigo[c]["pais"])
            elegido = por_codigo[codigo]
        else:
            st.caption("Se asigna al grupo cuyo centro está más cerca.")
            for v in variables:
                generacion = v == "gpc_kg_hab_dia"
                valores[v] = st.number_input(etiquetas[v], 0.0, 10.0 if generacion else 100.0,
                                             float(round(info["medianas"][v], 1)), 0.1 if generacion else 0.5)
            suma = sum(x for v, x in valores.items() if v.startswith("comp_"))
            st.caption(f"Suma de la composición: {suma:.1f} % (el resto: caucho, madera y jardín).")
    with salida:
        if elegido is None and suma > 100.5:
            st.error(f"La composición suma {suma:.1f} %: no puede pasar de 100 %.")
            return None
        try:
            r = api.perfil_pais(elegido["iso3c"]) if elegido else api.asignar_perfil(valores)
        except api.ErrorAPI as error:
            aviso_error(str(error))
            return elegido
        _perfil(info, r)
    return elegido


def _perfil(info: dict, r: dict) -> None:
    variables, nombres = info["variables"], info["nombres"]
    c = str(r["cluster"])
    grupo, perfil = nombres[c], info["meta"]["perfiles"][c]
    st.subheader(grupo["nombre"], anchor=False)
    st.caption(f"Clúster {c} · {perfil['n_paises']} países")
    if r["en_frontera"]:
        st.warning("El perfil está casi a la misma distancia de dos grupos: la asignación es poco firme.")
    if grupo["descripcion"]:
        st.info(grupo["descripcion"])
    if r["distancias"]:
        st.caption("Distancia a cada grupo (menor es más parecido): "
                   + " · ".join(f"clúster {k}: {d:.2f}" for k, d in r["distancias"].items()))
    etiquetas = [info["etiquetas"][v] for v in variables]
    st.table([{"Variable": info["etiquetas"][v], "Valor": f"{r['valores'][v]:.2f}",
               "Mediana del grupo": f"{perfil['mediana'][v]:.2f}",
               "Mediana global": f"{info['medianas'][v]:.2f}"} for v in variables])

    def desviacion(valores):
        return [(valores[v] - info["medianas"][v]) / info["desviaciones"][v] for v in variables]

    graficos.barras_grupo(etiquetas, {"Este perfil": desviacion(r["valores"]),
                                      "Mediana del grupo": desviacion(perfil["mediana"])},
                          "Frente al promedio de los países (desviaciones estándar)")
    st.markdown("**Países más parecidos**")
    st.table([{"País": v["pais"], "Grupo": nombres[str(v["cluster"])]["nombre"], "Ingreso": v["income_id"],
               "Región": v["region_id"], "Distancia": f"{v['distancia']:.2f}"} for v in r["vecinos"]])
    fuera = sum(v["cluster"] != r["cluster"] for v in r["vecinos"])
    if fuera:
        st.caption(f"{fuera} de los 5 países más parecidos son de otro grupo: los límites son difusos.")


def _mapa(info: dict, paises: list[dict], elegido: dict | None) -> None:
    nombres, variables = info["nombres"], info["variables"]
    puntos = {nombres[k]["nombre"]: [p for p in paises if str(p["cluster"]) == k] for k in nombres}
    var = info["varianza"]
    graficos.mapa_paises(puntos, [f"PC1 ({var[0]:.0%} de la varianza)", f"PC2 ({var[1]:.0%})"], elegido)
    st.caption("El mapa resume 7 dimensiones en 2: dos países cercanos aquí pueden ser distintos en otras.")
    graficos.calor_perfiles([[info["z"][k][v] for v in variables] for k in nombres],
                            [info["etiquetas"][v] for v in variables],
                            [f"Clúster {k}" for k in nombres])
    for k, grupo in nombres.items():
        perfil = info["meta"]["perfiles"][k]
        with st.expander(f"{grupo['nombre']} (clúster {k}) · {perfil['n_paises']} países"):
            st.write(grupo["descripcion"])
            st.write("Ingreso de sus países: "
                     + ", ".join(f"{i}: {n}" for i, n in perfil["ingreso"].items()))
            st.write("Países más cercanos al centro: " + ", ".join(perfil["representativos"]))
            if grupo["politica"]:
                st.write(f"Política sugerida (orientativa, no sale de los datos): {grupo['politica']}")


def _metricas(info: dict) -> None:
    meta = info["meta"]
    st.subheader(meta["modelo"], anchor=False)
    m = meta["metricas"]
    for col, (titulo, clave) in zip(st.columns(3), [("Silhouette", "silhouette"),
                                                    ("Davies-Bouldin", "davies_bouldin"),
                                                    ("Calinski-Harabasz", "calinski_harabasz")], strict=True):
        col.metric(titulo, f"{m[clave]:.3f}", border=True)
    st.caption(f"{meta['paises_usados']} países usados y {len(meta['paises_descartados'])} descartados. "
               f"{meta['preprocesamiento']}. Regla: {meta['regla_seleccion']}.")
    for aviso in info["avisos_estructura"]:
        st.warning(aviso)
    st.markdown("**Comparación de algoritmos**")
    st.dataframe(meta["comparacion_algoritmos"], hide_index=True)
    sr = meta["mejor_sin_restricciones"]
    st.caption(f"Mejor Silhouette sin restricciones: {sr['algoritmo']} {sr['parametros']}, "
               f"{sr['n_clusters']} grupos, {sr['silhouette']:.3f} (sin contar el ruido).")
    st.markdown("**Contraste con ingreso y región**")
    st.table([{"Variable": k, **{m: round(x, 3) for m, x in v.items()}}
              for k, v in meta["contraste_externo"].items()])
    st.markdown("**Sensibilidad**")
    st.json(meta["sensibilidad"], expanded=False)
    for nombre, pie in (("codo", "Codo y Silhouette"), ("dendrograma", "Dendrograma"),
                        ("perfiles", "Perfiles de los grupos")):
        try:
            st.image(api.figura_clustering(nombre), caption=pie)
        except api.ErrorAPI:
            st.caption(f"{pie}: figura no disponible.")
    with st.expander("Países sin datos suficientes"):
        st.write(", ".join(str(p or "(sin nombre)") for p in meta["paises_descartados"]))
    st.caption(f"Limitaciones: {meta['notas']}")


def mostrar() -> None:
    encabezado("Clustering de países",
               "Agrupa países según cuánto residuo generan por habitante y de qué se compone.")
    try:
        with st.spinner("Cargando..."):
            info, paises = api.modelo_clustering(), api.paises_clustering()
    except api.ErrorAPI as error:
        aviso_error(str(error))
        return
    if not paises:
        aviso_sin_datos("No hay países agrupados.")
        return
    for aviso in info["avisos_nombres"] + info["avisos_estructura"][:1]:
        st.warning(aviso)
    explorar, mapa, metricas = st.tabs(["Explorar", "Mapa y grupos", "Modelo y métricas"])
    with explorar:
        elegido = _explorar(info, paises)
    with mapa:
        _mapa(info, paises, elegido)
    with metricas:
        _metricas(info)
    st.caption(f"{info['aviso']} Datos: Banco Mundial, What a Waste (CC-BY-4.0 según su ficha). Los nombres "
               "y políticas de los grupos son propuestas, no resultados del algoritmo.")
