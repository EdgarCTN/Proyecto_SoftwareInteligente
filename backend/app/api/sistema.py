"""Endpoints generales: salud y lista de módulos."""
from typing import Annotated

from fastapi import APIRouter, Depends, Response
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import ajustes
from app.db.sesion import obtener_sesion
from app.schemas.sistema import Modulo, Salud
from app.services.modulos import listar_modulos

router = APIRouter(prefix="/api", tags=["sistema"])


@router.get("/salud", response_model=Salud)
def salud(respuesta: Response, sesion: Annotated[Session, Depends(obtener_sesion)]):
    try:
        sesion.execute(text("SELECT 1"))
    except SQLAlchemyError:
        respuesta.status_code = 503
        return Salud(estado="error", base_datos="error")
    return Salud(estado="ok", base_datos="ok")


@router.get("/modulos", response_model=list[Modulo])
def modulos():
    return listar_modulos(ajustes.models_dir, ajustes.data_dir)
