"""Entrada y salida del resumen."""
from typing import Literal

from pydantic import BaseModel, Field


class Peticion(BaseModel):
    texto: str = Field(max_length=300_000)
    metodo: Literal["extractivo", "abstractivo"] = "extractivo"
    oraciones: int = Field(3, ge=1, le=8)


class Resumen(BaseModel):
    resumen: str
    palabras_original: int
    palabras_resumen: int
    segundos: float
    avisos: list[str]
    datos_no_respaldados: list[str] | None
