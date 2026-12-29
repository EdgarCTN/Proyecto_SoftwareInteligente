"""Entradas y salidas de la predicción."""
from typing import Literal

from pydantic import BaseModel, Field


class Entrada(BaseModel):
    gdp: float = Field(ge=0, allow_inf_nan=False)
    poblacion: int = Field(ge=1000)
    region_id: str
    grupo_ingreso: Literal["HIC", "UMC", "LMC", "LIC"] | None = None


class Aviso(BaseModel):
    nivel: Literal["warning", "info"]
    texto: str


class Referencia(BaseModel):
    nombre: str
    media: float
    n: int


class Punto(BaseModel):
    gdp: float
    estimacion: float


class Estimacion(BaseModel):
    estimacion: float
    error_tipico: float
    total_t_anio: float
    valor_negativo: bool
    avisos: list[Aviso]
    referencias: list[Referencia]
    curva: list[Punto]


class Pais(BaseModel):
    iso3c: str
    nombre: str


class DetallePais(Pais):
    real: float | None
    ajuste: float
    diferencia: float | None
    extremo: bool
    referencias: list[Referencia]
