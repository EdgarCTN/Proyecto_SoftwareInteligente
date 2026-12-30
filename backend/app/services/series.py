"""Pronóstico mensual, igual que en app/modules/series_tiempo.py. No entrena."""
import json
import logging
import warnings
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd

from app.core.config import ajustes
from app.services.prediccion import NoDisponible

log = logging.getLogger(__name__)
SEMILLA = 42  # config.RANDOM_STATE
SIMPLES = ("ingenuo", "media_movil", "ingenuo_estacional")
NOMBRES = {"ingenuo": "Ingenuo (último valor)", "media_movil": "Media móvil 12 m",
           "ingenuo_estacional": "Ingenuo estacional", "ets": "ETS", "sarimax": "SARIMAX",
           "sarimax_sin_covid": "SARIMAX sin COVID en el entrenamiento", "lstm": "LSTM"}


def _ruta(carpeta, nombre: str):
    ruta = carpeta / nombre
    if not ruta.is_file():
        raise NoDisponible(f"Falta el archivo {nombre}.")
    return ruta


@lru_cache
def meta() -> dict:
    return json.loads(_ruta(ajustes.models_dir, "serie_meta.json").read_text(encoding="utf-8"))


def pronosticar(art: dict) -> pd.DataFrame:
    """Toneladas por mes para el horizonte máximo del artefacto."""
    h = int(art["horizonte_max"])
    inicio = pd.Timestamp(art["ultima_fecha"] + "-01") + pd.offsets.MonthBegin(1)
    idx = pd.date_range(inicio, periods=h, freq="MS")
    tipo, lo, hi = art["tipo"], None, None
    if tipo in SIMPLES:
        ult = np.asarray(art["ultimos_12_ton_dia"], dtype=float)
        p = {"ingenuo": np.repeat(ult[-1], h), "media_movil": np.repeat(ult.mean(), h),
             "ingenuo_estacional": np.resize(ult, h)}[tipo]
    elif tipo == "sarimax":
        cols = art["config"]["exog"]
        exog = pd.DataFrame({c: [art["exog_futuro"][c]] * h for c in cols}, index=idx) if cols else None
        fc = art["modelo"].get_forecast(h, exog=exog)
        ic, esc = fc.conf_int(alpha=0.05), art["escala"]
        p, lo, hi = fc.predicted_mean.values * esc, ic.iloc[:, 0].values * esc, ic.iloc[:, 1].values * esc
    elif tipo == "ets":
        modelo, esc = art["modelo"], art["escala"]
        n = int(modelo.nobs)
        # Intervalos simulados: la semilla del entrenamiento los hace repetibles
        sf = modelo.get_prediction(start=n, end=n + h - 1,
                                   rng=np.random.default_rng(SEMILLA)).summary_frame(alpha=0.05)
        p, lo, hi = sf["mean"].values * esc, sf["pi_lower"].values * esc, sf["pi_upper"].values * esc
    elif tipo == "lstm":
        from tensorflow import keras

        salidas = []
        for nombre in art["keras"]:
            modelo = keras.models.load_model(_ruta(ajustes.models_dir, nombre))
            ventana, pasos = list(art["ultimos_escalados"]), []
            for _ in range(h):  # pronóstico recursivo
                x = np.array(ventana[-art["look_back"]:], dtype="float32").reshape(1, art["look_back"], 1)
                v = float(modelo(x, training=False)[0, 0])
                pasos.append(v)
                ventana.append(v)
            salidas.append(pasos)
        p = np.mean(salidas, axis=0) * (art["escalador_max"] - art["escalador_min"]) + art["escalador_min"]
    else:
        raise ValueError(f"Tipo de modelo desconocido: {tipo}")
    dias, nan = np.asarray(idx.days_in_month), np.full(h, np.nan)
    return pd.DataFrame({"pronostico": p * dias, "inferior": nan if lo is None else lo * dias,
                         "superior": nan if hi is None else hi * dias}, index=idx)


# Se calcula una vez por serie mientras la API está en marcha
@lru_cache
def _completo(sid: str) -> tuple[pd.DataFrame, str]:
    ms = meta()["series"][sid]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return pronosticar(joblib.load(_ruta(ajustes.models_dir, ms["archivo_modelo"]))), "modelo"
    except Exception as error:  # respaldo: la tabla que dejó el entrenamiento
        log.warning("No se pudo usar el modelo de la serie %s", sid, exc_info=True)
        ruta = ajustes.data_dir / ms["archivo_pronostico"]
        if not ruta.is_file():
            raise NoDisponible(f"No se pudo usar el modelo de la serie {sid} ni hay tabla de respaldo.") \
                from error
        d = pd.read_csv(ruta, parse_dates=["fecha"], index_col="fecha")
        return d.rename(columns={"pronostico_ton_mes": "pronostico", "inferior_ton_mes": "inferior",
                                 "superior_ton_mes": "superior"}), "csv"


def _miles(x: float) -> str:
    return f"{x:,.0f}".replace(",", " ")


def comparacion(tabla: dict, ganador: str) -> list[str]:
    if ganador == "ingenuo_estacional" or "ingenuo_estacional" not in tabla:
        return ["El modelo elegido es el propio ingenuo estacional: ninguno lo superó en la validación."]
    g, b = tabla[ganador], tabla["ingenuo_estacional"]
    frases = []
    for titulo, pre, suf in (("En validación (4 ventanas de 12 meses)", "", "_val"),
                             ("En la prueba (últimos 12 meses)", "test_", "")):
        rmse, mae, mape = (f"{pre}{m}{suf}" for m in ("RMSE", "MAE", "MAPE"))
        frases.append(f"{titulo}: RMSE {_miles(g[rmse])} t/mes frente a {_miles(b[rmse])} del ingenuo "
                      f"estacional ({(g[rmse] / b[rmse] - 1) * 100:+.0f} %); MAE {_miles(g[mae])} frente a "
                      f"{_miles(b[mae])}; MAPE {g[mape]:.1f} % frente a {b[mape]:.1f} %.")
    peor = [m for m in ("RMSE", "MAE", "MAPE") if g[f"test_{m}"] > b[f"test_{m}"]]
    if peor:
        frases.append("En la prueba el modelo elegido no mejora al ingenuo estacional en: "
                      f"{', '.join(peor)}. Es una sola ventana y es menos estable que la validación.")
    return frases


def consultar(sid: str, meses: int, historico: int) -> dict | None:
    ms = meta()["series"].get(sid)
    if ms is None:
        return None
    df, origen = _completo(sid)
    datos = pd.read_csv(_ruta(ajustes.data_dir, "serie_ciudad_mensual.csv"), parse_dates=["fecha"])
    serie = datos.set_index("fecha")[ms["columna"]].loc[ms["inicio"] + "-01":]
    if historico:
        serie = serie.iloc[-historico:]

    def numero(v):
        return None if pd.isna(v) else float(v)

    return {
        "origen": origen,
        "puntos": [{"fecha": f.strftime("%Y-%m"), "pronostico": float(r.pronostico),
                    "inferior": numero(r.inferior), "superior": numero(r.superior)}
                   for f, r in zip(df.index[:meses], df.iloc[:meses].itertuples(), strict=True)],
        "historico": [{"fecha": f.strftime("%Y-%m"), "valor": numero(v)} for f, v in serie.items()],
        "comparacion": comparacion(ms["tabla_modelos"], ms["ganador"]),
    }
