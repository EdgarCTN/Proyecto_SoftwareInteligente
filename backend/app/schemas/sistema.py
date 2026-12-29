"""Forma de las respuestas de salud y de módulos."""
from typing import Literal

from pydantic import BaseModel


class Salud(BaseModel):
    estado: Literal["ok", "error"]
    base_datos: Literal["ok", "error"]


class Modulo(BaseModel):
    id: str
    titulo: str
    descripcion: str
    disponible: bool
    faltan: list[str]
