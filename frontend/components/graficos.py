"""Gráficos de Plotly con los colores del tema."""
import plotly.graph_objects as go
import streamlit as st

from styles.tema import VERDE


def _mostrar(figura: go.Figure, titulo: str, eje_y: str = "") -> None:
    figura.update_layout(title=titulo, yaxis_title=eje_y, margin={"t": 50, "b": 20}, showlegend=False)
    st.plotly_chart(figura)


def comparacion(nombres: list, valores: list, errores: list, titulo: str) -> None:
    barras = go.Bar(x=nombres, y=valores, marker_color=VERDE, error_y={"type": "data", "array": errores})
    _mostrar(go.Figure(barras), titulo, "kg/hab/día")


def curva_pib(curva: list[dict], error: float, gdp: float, estimacion: float) -> None:
    x = [p["gdp"] for p in curva]
    arriba = [p["estimacion"] + error for p in curva]
    abajo = [max(p["estimacion"] - error, 0) for p in curva]
    figura = go.Figure([
        go.Scatter(x=x + x[::-1], y=arriba + abajo[::-1], fill="toself", line={"width": 0},
                   fillcolor="rgba(31,111,92,0.18)", name="Error típico"),
        go.Scatter(x=x, y=[p["estimacion"] for p in curva], line={"color": VERDE}, name="Estimación"),
        go.Scatter(x=[gdp], y=[estimacion], mode="markers", marker={"size": 12, "color": "#c98a1b"},
                   name="Tu valor"),
    ])
    figura.update_xaxes(type="log", title="PIB (escala logarítmica)")
    _mostrar(figura, "Estimación según el PIB (población y región fijas)", "kg/hab/día")


def importancia(valores: dict) -> None:
    orden = sorted(valores, key=valores.get)
    barras = go.Bar(x=[valores[v] for v in orden], y=orden, orientation="h", marker_color=VERDE)
    _mostrar(go.Figure(barras), "Importancia por permutación (aumento del RMSE)")


def matriz(valores: list, etiquetas: list) -> None:
    fracciones = [[v / max(sum(fila), 1) for v in fila] for fila in valores]
    mapa = go.Heatmap(z=fracciones, x=etiquetas, y=etiquetas, text=valores, texttemplate="%{text}",
                      colorscale="Greens", zmin=0, zmax=1)
    figura = go.Figure(mapa)
    figura.update_layout(xaxis_title="Predicho", yaxis_autorange="reversed", height=520)
    _mostrar(figura, "Matriz de confusión (color: fracción de cada fila)", "Real")


def pronostico(historico: list[dict], puntos: list[dict], titulo: str) -> None:
    fechas = [p["fecha"] for p in puntos]
    trazas = [go.Scatter(x=[h["fecha"] for h in historico], y=[h["valor"] for h in historico],
                         line={"color": VERDE}, name="Histórico"),
              go.Scatter(x=fechas, y=[p["pronostico"] for p in puntos],
                         line={"color": "#c98a1b", "dash": "dash"}, name="Pronóstico")]
    if puntos[0]["inferior"] is not None:
        arriba, abajo = [p["superior"] for p in puntos], [p["inferior"] for p in puntos]
        trazas.append(go.Scatter(x=fechas + fechas[::-1], y=arriba + abajo[::-1], fill="toself",
                                 line={"width": 0}, fillcolor="rgba(201,138,27,0.2)", name="Intervalo 95 %"))
    _mostrar(go.Figure(trazas), titulo, "toneladas por mes")
