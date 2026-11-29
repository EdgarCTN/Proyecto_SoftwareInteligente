"""Gráficos reutilizables (plotly) y visualización de métricas desde *_meta.json."""
import plotly.express as px
import plotly.graph_objects as go


def mostrar_metricas(meta):
    """Muestra las métricas del modelo (st.metric) y sus notas de limitación."""
    import streamlit as st
    metricas = meta.get("metricas", {})
    if not metricas:
        st.info("Este modelo no tiene métricas registradas.")
        return
    st.caption(f"Modelo: {meta.get('modelo', 'sin nombre')} · Fecha: {meta.get('fecha', 's/f')}")
    columnas = st.columns(len(metricas))
    for col, (nombre, valor) in zip(columnas, metricas.items()):
        col.metric(nombre, "pendiente" if valor is None else f"{valor:.4g}" if isinstance(valor, (int, float)) else str(valor))
    if meta.get("notas"):
        st.caption(f"Limitaciones: {meta['notas']}")


# Tonos medios, legibles sobre fondo claro y oscuro. Las series también se distinguen por trazo o forma, no solo por color.
PALETA = ["#1f8a70", "#2f6fb3", "#c98a1b", "#8a63b8", "#c2455a", "#66727f"]


def aplicar_estilo(fig):
    """Aspecto común de los gráficos: márgenes y paleta."""
    fig.update_layout(margin={"t": 50, "b": 20}, colorway=PALETA)
    return fig


def grafico_barras(df, x, y, titulo="", color=None):
    return aplicar_estilo(px.bar(df, x=x, y=y, color=color, title=titulo, color_discrete_sequence=PALETA))


def grafico_pronostico(historico, pronostico, inferior=None, superior=None, titulo="", unidad=""):
    """Serie histórica + pronóstico (+ banda de intervalo). Entradas: pd.Series con índice de fechas."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=historico.index, y=historico.values, name="Histórico", mode="lines"))
    fig.add_trace(go.Scatter(x=pronostico.index, y=pronostico.values, name="Pronóstico", mode="lines",
                             line=dict(dash="dash")))
    if inferior is not None and superior is not None:
        fig.add_trace(go.Scatter(x=list(superior.index) + list(inferior.index[::-1]),
                                 y=list(superior.values) + list(inferior.values[::-1]),
                                 fill="toself", line=dict(width=0), name="Intervalo", opacity=0.25))
    fig.update_layout(title=titulo, yaxis_title=unidad)
    return aplicar_estilo(fig)
