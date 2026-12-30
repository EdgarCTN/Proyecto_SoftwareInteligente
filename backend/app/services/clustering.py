"""Perfiles de países, igual que en app/modules/clustering.py. No entrena."""
import json
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd

from app.core.config import ajustes
from app.services.prediccion import NoDisponible

ETIQUETAS = {"gpc_kg_hab_dia": "Generación (kg/hab/día)", "comp_food_organic_waste_pct": "Orgánico (%)",
             "comp_paper_cardboard_pct": "Papel y cartón (%)", "comp_plastic_pct": "Plástico (%)",
             "comp_glass_pct": "Vidrio (%)", "comp_metal_pct": "Metal (%)", "comp_other_pct": "Otros (%)"}


def _ruta(carpeta, nombre: str):
    ruta = carpeta / nombre
    if not ruta.is_file():
        raise NoDisponible(f"Falta el archivo {nombre}.")
    return ruta


def _json(nombre: str) -> dict:
    return json.loads(_ruta(ajustes.models_dir, nombre).read_text(encoding="utf-8"))


@lru_cache
def meta() -> dict:
    return _json("clustering_meta.json")


@lru_cache
def _art() -> dict:
    return joblib.load(_ruta(ajustes.models_dir, "clustering_mejor.pkl"))


@lru_cache
def _paises() -> pd.DataFrame:
    df = pd.read_csv(_ruta(ajustes.data_dir, "clustering_paises.csv"))
    df["pais"] = df["pais"].fillna(df["iso3c"]).astype(str)
    return df


def _nombres() -> tuple[dict, list[str]]:
    """Nombre, descripción y política por clúster; numera si el archivo no corresponde al modelo."""
    base = {int(c): {"nombre": f"Clúster {c}", "descripcion": "", "politica": ""} for c in meta()["clases"]}
    if not (ajustes.models_dir / "clustering_nombres.json").is_file():
        return base, ["No hay archivo de nombres: los clústeres se muestran numerados."]
    datos = _json("clustering_nombres.json")
    esperado = {int(k): v for k, v in datos.get("tamanos_de_la_ejecucion", {}).items()}
    if esperado != {int(c): p["n_paises"] for c, p in meta().get("perfiles", {}).items()}:
        return base, ["Los nombres de los grupos son de otra ejecución; se muestran numerados."]
    for k, v in datos.get("clusters", {}).items():
        base[int(k)].update(v)
    return base, []


def _avisos_estructura() -> list[str]:
    avisos = []
    sil = meta()["metricas"].get("silhouette")
    if sil is not None and sil <= 0.25:
        avisos.append(f"El Silhouette es {sil:.3f} (≤ 0.25): los grupos no están bien separados y son una "
                      "tipología orientativa.")
    est = meta().get("estabilidad")
    if est and est["ARI_media"] < 0.8:
        avisos.append(f"Estabilidad moderada: con el 80 % de los países, el ARI medio es "
                      f"{est['ARI_media']:.2f} ± {est['ARI_desv']:.2f} (mínimo {est['ARI_min']:.2f}).")
    clr = meta().get("sensibilidad", {}).get("CLR")
    if clr and clr["ARI_vs_principal"] < 0.5:
        avisos.append(f"Con otro preprocesamiento concuerda poco (ARI {clr['ARI_vs_principal']:.2f}).")
    return avisos


def informacion() -> dict:
    df, variables = _paises(), _art()["variables"]
    nombres, avisos = _nombres()
    z = (df.groupby("cluster")[variables].median() - df[variables].median()) / df[variables].std()
    return {
        "meta": meta(), "variables": variables, "etiquetas": ETIQUETAS, "nombres": nombres,
        "avisos_nombres": avisos, "avisos_estructura": _avisos_estructura(),
        "medianas": df[variables].median().to_dict(), "desviaciones": df[variables].std().to_dict(),
        "z": {int(k): fila.to_dict() for k, fila in z.iterrows()},
        "varianza": _art()["pca"].explained_variance_ratio_.tolist(),
    }


def paises() -> list[dict]:
    columnas = ["iso3c", "pais", "cluster", "income_id", "region_id", "pc1", "pc2"]
    return json.loads(_paises().sort_values("pais")[columnas].to_json(orient="records"))


def _vecinos(x: np.ndarray, excluir: str | None = None) -> list[dict]:
    df = _paises()
    distancias = np.linalg.norm(_art()["prep"].transform(df[_art()["variables"]]) - x, axis=1)
    tabla = df.assign(distancia=distancias)
    if excluir:
        tabla = tabla[tabla["iso3c"] != excluir]
    columnas = ["pais", "iso3c", "cluster", "income_id", "region_id", "distancia"]
    return json.loads(tabla.sort_values("distancia").head(5)[columnas].to_json(orient="records",
                                                                               double_precision=12))


def perfil_pais(iso3c: str) -> dict | None:
    df, variables = _paises(), _art()["variables"]
    filas = df[df["iso3c"] == iso3c]
    if filas.empty:
        return None
    x = _art()["prep"].transform(filas.head(1)[variables])[0]
    fila = filas.iloc[0]
    return {"cluster": int(fila["cluster"]), "valores": {v: float(fila[v]) for v in variables},
            "vecinos": _vecinos(x, excluir=iso3c), "distancias": None, "en_frontera": False}


def asignar(valores: dict) -> dict:
    """Asigna un perfil nuevo al centroide más cercano en el espacio estandarizado."""
    art = _art()
    x = art["prep"].transform(pd.DataFrame([{v: valores[v] for v in art["variables"]}]))[0]
    dist = np.linalg.norm(art["centroides"] - x, axis=1)
    orden = sorted(dist)
    margen = (orden[1] - orden[0]) / orden[1] if len(orden) > 1 and orden[1] > 0 else 1.0
    return {"cluster": int(art["ids_cluster"][int(np.argmin(dist))]), "valores": valores,
            "vecinos": _vecinos(x), "en_frontera": bool(margen < 0.15),
            "distancias": {int(k): float(d) for k, d in zip(art["ids_cluster"], dist, strict=True)}}
