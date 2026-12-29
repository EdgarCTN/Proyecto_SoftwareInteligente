"""Lógica de la predicción, igual que en app/modules/prediccion.py. No entrena nada."""
import json
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from app.core.config import ajustes
from app.schemas.prediccion import Aviso, DetallePais, Entrada, Estimacion, Pais, Punto, Referencia


class NoDisponible(Exception):
    """Falta un archivo del módulo."""


class DatoInvalido(Exception):
    """La petición no sirve para este modelo."""


def _existe(ruta: Path) -> Path:
    if not ruta.is_file():
        raise NoDisponible(f"Falta el archivo {ruta.name}.")
    return ruta


# lru_cache: cada archivo se lee una sola vez mientras la API está en marcha
@lru_cache
def meta() -> dict:
    return json.loads(_existe(ajustes.models_dir / "prediccion_meta.json").read_text(encoding="utf-8"))


@lru_cache
def _modelo():
    return joblib.load(_existe(ajustes.models_dir / "prediccion_mejor.pkl"))


@lru_cache
def _datos() -> pd.DataFrame:
    df = pd.read_csv(_existe(ajustes.data_dir / "paises_residuos.csv"))
    df["pais"] = df["pais"].fillna(df["iso3c"]).astype(str)
    return df


def _predecir(tabla: pd.DataFrame) -> tuple[np.ndarray, bool]:
    pred = np.asarray(_modelo().predict(tabla[meta()["features"]]), dtype=float)
    return np.clip(pred, 0.0, None), bool((pred < 0).any())


def _miles(valor: float) -> str:
    return f"{valor:,.0f}".replace(",", " ")


def _avisos(gdp: float, poblacion: int) -> list[Aviso]:
    rangos = meta()["rangos_variables"]
    avisos = []
    for clave, valor, nombre in (("gdp", gdp, "El PIB"), ("poblacion", poblacion, "La población")):
        r = rangos[clave]
        if not r["min"] <= valor <= r["max"]:
            avisos.append(Aviso(nivel="warning", texto=(
                f"{nombre} está fuera del rango de los países usados para entrenar ({_miles(r['min'])} a "
                f"{_miles(r['max'])}): es una extrapolación y la estimación es poco fiable.")))
        elif not r["p05"] <= valor <= r["p95"]:
            avisos.append(Aviso(nivel="info", texto=(
                f"{nombre} está en los extremos del rango de entrenamiento (fuera del percentil 5 a 95).")))
    if poblacion < rangos["poblacion"]["p05"] and gdp > rangos["gdp"]["mediana"]:
        extremos = ", ".join(meta()["extremos"])
        avisos.append(Aviso(nivel="warning", texto=(
            "Perfil de territorio pequeño de ingreso alto. Los 5 países con mayor generación per cápita "
            f"del dataset ({extremos}) son de este tipo y hay pocos casos parecidos: trata la estimación "
            "con más cautela.")))
    return avisos


def _referencias(region: str, grupo: str | None) -> list[Referencia]:
    tablas = meta()["referencias_app"]
    lista = []
    for tipo, clave, nombre in (("por_region", region, "región"), ("por_ingreso", grupo, "grupo")):
        dato = tablas[tipo].get(clave)
        if dato:
            lista.append(Referencia(nombre=f"Promedio {nombre} {clave}", media=dato["media"], n=dato["n"]))
    return lista


def estimar(entrada: Entrada) -> Estimacion:
    regiones = meta()["categorias"]["region_id"]
    if entrada.region_id not in regiones:
        raise DatoInvalido(f"Región desconocida. Usa una de: {', '.join(regiones)}.")
    fila = {"gdp": entrada.gdp, "poblacion": entrada.poblacion, "region_id": entrada.region_id}
    pred, negativo = _predecir(pd.DataFrame([fila]))
    valor = float(pred[0])

    r = meta()["rangos_variables"]["gdp"]
    grilla = np.geomspace(max(r["min"], 1.0), r["max"], 60)
    curva, _ = _predecir(pd.DataFrame({"gdp": grilla, "poblacion": [entrada.poblacion] * 60,
                                       "region_id": [entrada.region_id] * 60}))
    return Estimacion(
        estimacion=valor,
        error_tipico=meta()["metricas"]["RMSE"],
        total_t_anio=valor * entrada.poblacion * 365 / 1000,
        valor_negativo=negativo,
        avisos=_avisos(entrada.gdp, entrada.poblacion),
        referencias=_referencias(entrada.region_id, entrada.grupo_ingreso),
        curva=[Punto(gdp=g, estimacion=e) for g, e in zip(grilla, curva, strict=True)],
    )


def paises() -> list[Pais]:
    df = _datos().sort_values("pais")
    return [Pais(iso3c=i, nombre=n) for i, n in zip(df["iso3c"], df["pais"], strict=True)]


def detalle_pais(iso3c: str) -> DetallePais | None:
    df = _datos()
    filas = df[df["iso3c"] == iso3c]
    if filas.empty:
        return None
    fila = filas.iloc[0]
    try:
        pred, _ = _predecir(filas.head(1))
    except ValueError as error:
        raise DatoInvalido("A este país le faltan datos que el modelo necesita.") from error
    ajuste = float(pred[0])
    real = None if pd.isna(fila["gpc_kg_hab_dia"]) else float(fila["gpc_kg_hab_dia"])
    return DetallePais(
        iso3c=iso3c, nombre=fila["pais"], real=real, ajuste=ajuste,
        diferencia=None if real is None else ajuste - real,
        extremo=iso3c in meta()["extremos"],
        referencias=_referencias(fila["region_id"], fila["income_id"]),
    )
