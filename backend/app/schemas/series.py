"""Respuesta del pronóstico."""
from typing import Literal

from pydantic import BaseModel


class PuntoPronostico(BaseModel):
    fecha: str
    pronostico: float
    inferior: float | None
    superior: float | None


class Observado(BaseModel):
    fecha: str
    valor: float | None


class Pronostico(BaseModel):
    origen: Literal["modelo", "csv"]
    puntos: list[PuntoPronostico]
    historico: list[Observado]
    comparacion: list[str]
