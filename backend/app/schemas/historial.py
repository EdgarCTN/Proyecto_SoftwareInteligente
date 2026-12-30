"""Salida del historial."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class Registro(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    modulo: str
    entrada: dict
    resultado: dict
    creado: datetime


class Pagina(BaseModel):
    total: int
    elementos: list[Registro]
