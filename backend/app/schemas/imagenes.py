"""Respuesta de la clasificación."""
from pydantic import BaseModel


class Probabilidad(BaseModel):
    clase: str
    nombre: str
    probabilidad: float


class Peligro(BaseModel):
    nombre: str
    principal: bool


class Contenedor(BaseModel):
    color: str
    hex: str
    contenedor: str
    origen: str
    nota: str


class Confusion(BaseModel):
    nombre: str
    n: int


class Fiabilidad(BaseModel):
    precision: float
    recall: float
    n: int
    confundidas: list[Confusion]


class Clasificacion(BaseModel):
    clase: str
    nombre: str
    confianza: float
    confianza_baja: bool
    probabilidades: list[Probabilidad]
    peligro: Peligro | None
    contenedores: dict[str, Contenedor | None]
    fiabilidad: Fiabilidad
