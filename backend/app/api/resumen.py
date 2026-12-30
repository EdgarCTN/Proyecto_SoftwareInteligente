"""Endpoints de resumen."""
from fastapi import APIRouter

from app.schemas.resumen import Peticion, Resumen
from app.services import resumen

router = APIRouter(prefix="/api/resumen", tags=["resumen"])


@router.get("/modelo")
def modelo() -> dict:
    return resumen.informacion()


@router.post("", response_model=Resumen)
def resumir(peticion: Peticion):
    return resumen.resumir(peticion.texto, peticion.metodo, peticion.oraciones)
